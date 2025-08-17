-- ====================================================================
-- 01_warehouse_setup.sql
--
-- Description: Creates the general-purpose virtual warehouse for the project.
--              MUST BE RUN BY A USER WITH THE SYSADMIN ROLE.
-- ====================================================================

USE ROLE SYSADMIN;

CREATE WAREHOUSE IF NOT EXISTS COMPUTE_WH
  WAREHOUSE_SIZE = 'XSMALL'
  AUTO_SUSPEND = 300
  AUTO_RESUME = TRUE
  INITIALLY_SUSPENDED = TRUE;
