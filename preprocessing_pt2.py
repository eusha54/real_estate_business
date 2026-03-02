import pandas as pd
import numpy as np

df = pd.read_csv(r'data/ames_housing_dataset.csv')
df = df.drop('order', axis=1)

### preprocessings final

# converting float pid to integer
df.pid = df.pid.astype(int)

### basement related
bsmt_str = ['bsmt_qual', "bsmt_cond", "bsmt_exposure",  "bsmt_fin_type_2", "bsmt_fin_type_1"] 
bsmt_num = ["bsmt_fin_sf_1", "bsmt_unf_sf", "total_bsmt_sf", "bsmt_full_bath", "bsmt_half_bath", "bsmt_fin_sf_2"]

# if bsmt is unavailable bathroom count must be zero
df.loc[df.bsmt_qual=='unavailable', bsmt_num] = 0
df.loc[df.bsmt_qual=='unavailable', bsmt_str] = 'unavailable'

# filling missing basement with unavailable and 0
df.loc[df.bsmt_cond=='missing',bsmt_num] = 0
df.loc[df.bsmt_cond=='missing',bsmt_str] = 'unavailable'

# filling missing bsmt_exposure and bsmt_fin_type_2 with mode
df.loc[df.bsmt_exposure=='missing', 'bsmt_exposure'] = df.bsmt_exposure.mode()[0]
df.loc[df.bsmt_fin_type_2=='missing', 'bsmt_fin_type_2'] = df.bsmt_fin_type_2.mode()[0]


# garage related

# pid 910201180 (missing garage cars and area) 
    # garage cars? (dual mode: 1, 2)
    # garage_area? 
        # from 1915 to 1930, grouped based on neighborhood, house_style and found 5 houses and all of them have 1 car garage with median garage_area = 250

df.loc[df.pid == 910201180 , ["garage_cars", "garage_area"]] = [1,250]

# filling garage_finish with mode
# filling garage_qual with mode
# filling garage_cond with mode
df.loc[df.garage_finish=="missing", ['garage_finish', 'garage_qual', 'garage_cond']] = [df.garage_finish.mode()[0], df.garage_qual.mode()[0], df.garage_cond.mode()[0]]

# pid 916384070 (garage_blt_yr==2207)
    # likely correct form 2007
    # garage added during remodeling house
df.loc[df.garage_yr_blt==2207, "garage_yr_blt"] = 2007

# 157 garage_blt_yr is missing due to unavailable garage, 2 actual missing, filling with year_built 
df.loc[(df.garage_type != "unavailable") & df.garage_yr_blt.isna(), "garage_yr_blt"] = df.loc[(df.garage_type != "unavailable") & df.garage_yr_blt.isna(), "year_built"]


# built year 2006, so modern house, more likely to have electrical = SBrkr 
df.loc[df.electrical=="missing", "electrical"] = df.electrical.mode()[0]


### mas vnr related

# seems like mas_vnr_area==1 is flag value, replacing 0, also replacing missing values with 0 
df.loc[df.mas_vnr_area==1, 'mas_vnr_area'] = 0
df.mas_vnr_area = df.mas_vnr_area.fillna(0)

# replacing missing mas_vnr_type with unavailable
df.mas_vnr_type = df.mas_vnr_type.replace("missing", "unavailable")

# mas_vnr_type is available but mas_vnr_area==0, replacing them with median of respective vnr_type
vnr_median = df.loc[df.mas_vnr_area>0].groupby('mas_vnr_type').mas_vnr_area.median()
mask = (df.mas_vnr_area==0) & (df.mas_vnr_type!="unavailable")
df.loc[mask, 'mas_vnr_area'] = df.loc[mask, 'mas_vnr_type'].map(vnr_median)


# found 4 rows with mas_vnr_type==unavailable and mas_vnr_area>0, replacing them with mode of mas_vnr_type
df.loc[(df.mas_vnr_type == "unavailable") & (df.mas_vnr_area > 0), "mas_vnr_type"] = df.loc[df.mas_vnr_area > 0, 'mas_vnr_type'].mode()[0]

### lot frontage related

# Group by Neighborhood and LotConfig to find a more specific median
df['lot_frontage'] = df.groupby('neighborhood')['lot_frontage'].transform(
    lambda x: x.fillna(x.median())
)
# Fallback: If a neighborhood is so small it still has NaNs, fill with the global median
df['lot_frontage'] = df['lot_frontage'].fillna(df['lot_frontage'].median())

df.to_csv(r'data/ames_housing_dataset_cleaned.csv', index=False)