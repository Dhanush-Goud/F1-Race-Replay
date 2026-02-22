import fastf1
import pandas as pd
import numpy as np
from datetime import timedelta

# Set the animation speed: 50ms interval = 20 frames per second (FPS)
FRAME_INTERVAL_MS = 50 

# Enable the FastF1 cache for faster loading on subsequent runs
fastf1.Cache.enable_cache('./f1_cache')

def get_session_data(year, gp, session_name):
    """Loads and returns the F1 session data."""
    try:
        session = fastf1.get_session(year, gp, session_name)
        # Load session data with necessary telemetry
        session.load(laps=True, telemetry=True, weather=False, messages=False)
        return session
    except Exception as e:
        print(f"Error loading session data: {e}")
        return None

def calculate_gaps(df):
    """Calculates the distance gap (in meters) to the car ahead."""
    df = df.sort_values(by='Distance', ascending=False).reset_index(drop=True)
    df['Distance_Gap'] = df['Distance'].diff().shift(-1) * -1 
    return df

def generate_frames(year, gp, session_name):
    """Loads data and generates a list of pre-calculated frames for the animation."""
    session = get_session_data(year, gp, session_name)
    if session is None:
        return None, None, None
    
    # Filter for accurate laps
    laps = session.laps.pick_quicklaps().loc[session.laps['IsAccurate']].reset_index(drop=True)
    
    if laps.empty:
        print("ERROR: No accurate laps with telemetry found.")
        return None, None, None

    # Get standings from session results 
    try:
        session_results = session.results.reset_index(drop=True)
        initial_standings = session_results[['Abbreviation', 'TeamColor', 'Position', 'DriverNumber']]
    except Exception:
        print("ERROR: Could not access session.results.")
        return None, None, None 
    
    all_telemetry = []
    last_lap_end_time_ms = laps['Time'].max().total_seconds() * 1000 
    time_grid = np.arange(0, last_lap_end_time_ms, FRAME_INTERVAL_MS)

    driver_colors_map = {row['Abbreviation']: f"#{row['TeamColor']}" for index, row in session_results.iterrows()}
    
    for driver_abbr in initial_standings['Abbreviation']:
        try:
            # FIX: Use laps.pick_driver().get_pos_data() for newer FastF1 versions
            driver_laps = session.laps.pick_driver(driver_abbr)
            pos_data = driver_laps.get_pos_data()

            if pos_data.empty or pos_data['X'].isnull().all():
                 continue

            pos_data = pos_data.loc[pos_data['X'].notnull() & pos_data['Y'].notnull()]
            pos_data['SessionTime_ms'] = pos_data['SessionTime'].dt.total_seconds() * 1000
            
            max_tel_time = pos_data['SessionTime_ms'].max()
            current_time_grid = time_grid[time_grid <= max_tel_time]
            
            x_interp = np.interp(current_time_grid, pos_data['SessionTime_ms'], pos_data['X'])
            y_interp = np.interp(current_time_grid, pos_data['SessionTime_ms'], pos_data['Y'])
            dist_interp = np.interp(current_time_grid, pos_data['SessionTime_ms'], pos_data['Distance'])

            df_interp = pd.DataFrame({
                'SessionTime_ms': current_time_grid,
                'X': x_interp,
                'Y': y_interp,
                'Distance': dist_interp,
                'Driver': driver_abbr,
                'Color': driver_colors_map.get(driver_abbr, '#FFFFFF')
            })
            all_telemetry.append(df_interp)
        except Exception as e:
            print(f"Skipping driver {driver_abbr}: {e}")

    if not all_telemetry:
        return None, None, None
        
    full_telemetry_df = pd.concat(all_telemetry).sort_values('SessionTime_ms').reset_index(drop=True)
    frames = []
    track_coords = full_telemetry_df[['X', 'Y']].drop_duplicates().values.tolist()
    
    for time_ms in full_telemetry_df['SessionTime_ms'].unique():
        frame_data = full_telemetry_df[full_telemetry_df['SessionTime_ms'] == time_ms].copy()
        if len(frame_data) > 1:
            frame_data = calculate_gaps(frame_data)
        else:
            frame_data['Distance_Gap'] = 0.0
            
        frame_data = frame_data.sort_values(by='Distance', ascending=False).reset_index(drop=True)
        
        frame_dict = {
            'time_ms': time_ms,
            'time_str': str(timedelta(milliseconds=int(time_ms))).split('.')[0],
            'lap': int(frame_data['Distance'].max() / 4500) + 1 if frame_data['Distance'].max() > 0 else 1, 
            'standings': frame_data.to_dict('records') 
        }
        frames.append(frame_dict)
        
    return frames, track_coords, initial_standings