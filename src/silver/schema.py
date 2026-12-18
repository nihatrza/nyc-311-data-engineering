RAW_COLUMNS = [
    "unique_key",
    "created_date",
    "closed_date",
    "agency",
    "agency_name",
    "complaint_type",
    "descriptor",
    "descriptor_2",
    "location_type",
    "incident_zip",
    "incident_address",
    "street_name",
    "cross_street_1",
    "cross_street_2",
    "intersection_street_1",
    "intersection_street_2",
    "address_type",
    "city",
    "landmark",
    "facility_type",
    "status",
    "due_date",
    "resolution_description",
    "resolution_action_updated_date",
    "community_board",
    "council_district",
    "police_precinct",
    "bbl",
    "borough",
    "x_coordinate_state_plane",
    "y_coordinate_state_plane",
    "open_data_channel_type",
    "park_facility_name",
    "park_borough",
    "vehicle_type",
    "taxi_company_borough",
    "taxi_pick_up_location",
    "bridge_highway_name",
    "bridge_highway_direction",
    "road_ramp",
    "bridge_highway_segment",
    "latitude",
    "longitude",
    "location",
    ":@computed_region_f5dn_yrer",
    ":@computed_region_yeji_bk3q",
    ":@computed_region_sbqj_enih",
    ":@computed_region_92fq_4b7q",
]

DATE_COLUMNS = {
    "created_date": "created_date_ts",
    "closed_date": "closed_date_ts",
    "due_date": "due_date_ts",
    "resolution_action_updated_date": "resolution_action_updated_date_ts",
}

QUALITY_FLAGS = [
    "closed_date_placeholder_1900",
    "closed_date_future_anomaly",
    "updated_date_future_anomaly",
    "created_date_parse_invalid",
    "closed_date_parse_invalid",
    "due_date_parse_invalid",
    "resolution_action_updated_date_parse_invalid",
    "closed_before_created",
]

DERIVED_COLUMNS = [
    *DATE_COLUMNS.values(),
    *QUALITY_FLAGS,
    "created_year",
]

SILVER_COLUMNS = [
    *RAW_COLUMNS,
    *DERIVED_COLUMNS,
]

if len(SILVER_COLUMNS) != 61:
    raise ValueError(
        f"Expected 61 Silver columns, got {len(SILVER_COLUMNS)}"
    )

if len(set(SILVER_COLUMNS)) != len(SILVER_COLUMNS):
    raise ValueError("Duplicate columns detected in Silver schema")
