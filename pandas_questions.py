"""Plotting referendum results in pandas.

In short, we want to make beautiful map to report results of a referendum. In
some way, we would like to depict results with something similar to the maps
that you can find here:
https://github.com/x-datascience-datacamp/datacamp-assignment-pandas/blob/main/example_map.png

To do that, you will load the data as pandas.DataFrame, merge the info and
aggregate them by regions and finally plot them on a map using `geopandas`.
"""
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt


def load_data():
    """Load data from the CSV files referundum/regions/departments."""
    referendum = pd.read_csv("data/referendum.csv", sep=';')
    regions = pd.read_csv("data/regions.csv")
    departments = pd.read_csv("data/departments.csv")
    return referendum, regions, departments


def merge_regions_and_departments(regions, departments):
    """Merge regions and departments in one DataFrame.

    The columns in the final DataFrame should be:
    ['code_reg', 'name_reg', 'code_dep', 'name_dep']
    """
    data_set = regions.merge(departments,
                             left_on="code",
                             right_on='region_code',
                             suffixes=('_reg', '_dep'))
    data_set = data_set[['code_reg', 'name_reg', 'code_dep', 'name_dep']]
    return data_set


def merge_referendum_and_areas(referendum, regions_and_departments):
    """Merge referendum and regions_and_departments in one DataFrame.

    You can drop the lines relative to DOM-TOM-COM departments, and the
    french living abroad, which all have a code that contains `Z`.

    DOM-TOM-COM departments are departements that are remote from metropolitan
    France, like Guadaloupe, Reunion, or Tahiti.
    """
    referendum = referendum[~referendum['Department code'].str.contains('Z')]
    regions_and_departments = regions_and_departments[
        ~regions_and_departments['code_reg'].str.contains('COM')]
    # Pads instead of regex
    #regions_and_departments.loc[
    # :, 'Department code'] = (
    # regions_and_departments['Department code'].str.zfill(2))
    regions_and_departments[
        'code_dep'] = regions_and_departments[
            'code_dep'].str.replace(
                r'^(0+)', '', regex=True).fillna('0')
    data_set = regions_and_departments.merge(
        referendum, how='outer', left_on='code_dep',
        right_on='Department code')
    data_set.dropna(inplace=True)
    return data_set


def compute_referendum_result_by_regions(referendum_and_areas):
    """Return a table with the absolute count for each region.

    The return DataFrame should be indexed by `code_reg` and have columns:
    ['name_reg', 'Registered', 'Abstentions', 'Null', 'Choice A', 'Choice B']
    """

    first_data = referendum_and_areas.groupby("code_reg")[[
        'Registered', 'Abstentions', 'Null', 'Choice A', 'Choice B']].sum()
    second_data = referendum_and_areas.groupby("code_reg")[[
        'name_reg']].first()
    data_set = first_data.merge(second_data, on='code_reg')
    return data_set


def plot_referendum_map(referendum_result_by_regions):
    """Plot a map with the results from the referendum.

    * Load the geographic data with geopandas from `regions.geojson`.
    * Merge these info into `referendum_result_by_regions`.
    * Use the method `GeoDataFrame.plot` to display the result map. The results
      should display the rate of 'Choice A' over all expressed ballots.
    * Return a gpd.GeoDataFrame with a column 'ratio' containing the results.
    """
    map = gpd.read_file('data/regions.geojson')
    print(map['code'].unique())
    referendum_result_by_regions = map.merge(
        referendum_result_by_regions, left_on='code', right_on='code_reg')
    print(referendum_result_by_regions.shape)
    print(referendum_result_by_regions.head(5))
    print(referendum_result_by_regions.columns)
    referendum_result_by_regions['ratio'] = referendum_result_by_regions[
        'Choice A']/(referendum_result_by_regions[
            'Choice A'] + referendum_result_by_regions['Choice B'])
    referendum_result_by_regions.plot('ratio')
    print(type(referendum_result_by_regions))
    return referendum_result_by_regions


if __name__ == "__main__":

    referendum, df_reg, df_dep = load_data()
    regions_and_departments = merge_regions_and_departments(
        df_reg, df_dep
    )
    referendum_and_areas = merge_referendum_and_areas(
        referendum, regions_and_departments
    )

    referendum_results = compute_referendum_result_by_regions(
        referendum_and_areas
    )
    print("ok")
    print(referendum_results)

    plot_referendum_map(referendum_results)
    plt.show()
