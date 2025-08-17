#!/bin/bash
echo "--- Running 01_warehouse_setup.sql ---"
snowsql.exe -f snowflake_setup/01_warehouse_setup.sql

echo "--- Running 02_database_setup.sql ---"
snowsql.exe -f snowflake_setup/02_database_setup.sql

echo "--- Running 03_schema_setup.sql ---"
snowsql.exe -f snowflake_setup/03_schema_setup.sql

echo "--- Running 04_roles_setup.sql ---"
snowsql.exe -f snowflake_setup/04_roles_setup.sql

echo "--- Setup Complete ---"