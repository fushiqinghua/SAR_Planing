Attributes {
    lat {
        String long_name "Latitude";
        String standard_name "latitude";
        String units "degrees_north";
        String point_spacing "even";
        String axis "Y";
        Int32 NAVO_code 1;
    }
    lon {
        String long_name "Longitude";
        String standard_name "longitude";
        String units "degrees_east";
        String modulo "360 degrees";
        String axis "X";
        Int32 NAVO_code 2;
    }
    time {
        String long_name "Valid Time";
        String units "hours since 2000-01-01 00:00:00";
        String time_origin "2000-01-01 00:00:00";
        String calendar "gregorian";
        String axis "T";
        Int32 NAVO_code 13;
    }
    tau {
        String long_name "Tau";
        String units "hours since analysis";
        String time_origin "2025-12-31 12:00:00";
        Int32 NAVO_code 56;
    }
    sst {
        String standard_name "sea_water_temperature";
        String units "degC";
        Int16 _FillValue -30000;
        Int16 missing_value -30000;
        Float32 scale_factor 0.001;
        Float32 add_offset 20.0;
        Float32 actual_range -2.2980003, 33.670002;
    }
    sss {
        Float32 add_offset 20.0;
        Int16 _FillValue -30000;
        Float32 scale_factor 0.001;
        String standard_name "sea_water_salinity";
        Int16 missing_value -30000;
        String units "psu";
        Float32 actual_range 0.88699913, 48.341003;
    }
    ssu {
        Float32 add_offset 0.0;
        Int16 _FillValue -30000;
        Float32 scale_factor 0.001;
        String standard_name "eastward_sea_water_velocity";
        Int16 missing_value -30000;
        String units "m/s";
        Float32 actual_range -3.0600002, 2.3000002;
    }
    ssv {
        Float32 add_offset 0.0;
        Int16 _FillValue -30000;
        Float32 scale_factor 0.001;
        String standard_name "northward_sea_water_velocity";
        Int16 missing_value -30000;
        String units "m/s";
        Float32 actual_range -2.512, 3.361;
    }
    sic {
        Float32 add_offset 0.0;
        Int16 _FillValue -30000;
        Float32 scale_factor 1.0E-4;
        String standard_name "sea_ice_area_fraction";
        Int16 missing_value -30000;
        String units "1";
        Float32 actual_range 0.0, 1.0;
    }
    sih {
        Float32 add_offset 0.0;
        Int16 _FillValue -30000;
        Float32 scale_factor 0.001;
        String standard_name "sea_ice_thickness";
        Int16 missing_value -30000;
        String units "m";
        Float32 actual_range 0.0, 8.757;
    }
    siu {
        Float32 add_offset 0.0;
        Int16 _FillValue -30000;
        Float32 scale_factor 0.001;
        String standard_name "eastward_sea_ice_velocity";
        Int16 missing_value -30000;
        String units "m/s";
        Float32 actual_range -2.7840002, 1.9480001;
    }
    siv {
        Float32 add_offset 0.0;
        Int16 _FillValue -30000;
        Float32 scale_factor 0.001;
        String standard_name "northward_sea_ice_velocity";
        Int16 missing_value -30000;
        String units "m/s";
        Float32 actual_range -2.7470002, 2.723;
    }
    surtx {
        Float32 add_offset 0.0;
        Int16 _FillValue -30000;
        Float32 scale_factor 0.001;
        String standard_name "surface_downward_eastward_stress";
        Int16 missing_value -30000;
        String units "Pa";
        Float32 actual_range -16.269001, 5.748;
    }
    surty {
        Float32 add_offset 0.0;
        Int16 _FillValue -30000;
        Float32 scale_factor 0.001;
        String standard_name "surface_downward_northward_stress";
        Int16 missing_value -30000;
        String units "Pa";
        Float32 actual_range -16.573, 8.5060005;
    }
    NC_GLOBAL {
        String institution "Fleet Numerical Meteorology and Oceanography Center (FNMOC)";
        String source "HYCOM archive file, GLBz0.04";
        String comment "p-grid";
        String field_type "instantaneous";
        String Conventions "CF-1.6 NAVO_netcdf_v1.1";
        String grid_name "glby0.08";
        String area_name "glby0.08";
        String classification_level "";
        String distribution_statement "Approved for public release; distribution unlimited.";
        String contact "FNMOC CDO, 831-657-1406";
        String operational_status "pre-operational";
        String generating_model "ESPC-D V02: HYCOM 2.2.99, CICE 5.1.2, expt_03.1";
        String input_data_source "FNMOC NAVGEM, Satellite SSH, SST, SMMI, in situ observations";
        String reference "https://portal.fnmoc.navy.mil/";
        String created_on "2026-01-01 00:41:00";
        String time_origin "2025-12-31 12:00:00";
    }
}
