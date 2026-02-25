import pandas as pd

def get_placement_df():
    placement_df = pd.read_csv('data/placement.csv')
    placement_df = placement_df.drop(['Sr No', 'Register Number', 'Name', 'Email'], axis=1, errors='ignore')
    return placement_df

# if __name__ == "__main__":
#     placement_df = get_placement_df()
#     print("Cleaned Data Preview:")
#     print(placement_df.head())
#     print(f"\nTotal Rows: {placement_df.shape[0]}")
#     print(f"Total Columns: {placement_df.shape[1]}")
