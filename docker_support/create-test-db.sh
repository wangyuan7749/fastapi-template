#!/bin/bash
set -e

echo "Creating test database"
# Create the test database, and grant the application user access to it
# (plus the per-worker _gwN databases used by pytest-xdist).
mysql -uroot -p"$MYSQL_ROOT_PASSWORD" <<-EOSQL
    CREATE DATABASE IF NOT EXISTS `$TEST_DB_NAME`
        CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;
    GRANT ALL PRIVILEGES ON `$TEST_DB_NAME`.* TO '$MYSQL_USER'@'%';
    GRANT ALL PRIVILEGES ON `${TEST_DB_NAME}_gw%`.* TO '$MYSQL_USER'@'%';
    FLUSH PRIVILEGES;
EOSQL
