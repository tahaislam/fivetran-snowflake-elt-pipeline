-- ====================================================================
-- 02_database_setup.sql
--
-- Description: Creates the single, unified database for the project.
--              MUST BE RUN BY A USER WITH THE SYSADMIN ROLE.
-- ====================================================================

USE ROLE SYSADMIN;

CREATE DATABASE IF NOT EXISTS PROJECT_DB;
