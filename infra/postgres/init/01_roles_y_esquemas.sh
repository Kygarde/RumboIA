#!/bin/bash
# Crea un rol y un esquema por servicio (database-per-service lógico, 07_MODELO_DATOS.md §1).
# Cada servicio solo puede tocar SU esquema. Lo ejecuta la imagen oficial de Postgres al iniciar por primera vez.
set -euo pipefail

psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" <<-SQL
  CREATE EXTENSION IF NOT EXISTS citext;
  REVOKE CREATE ON SCHEMA public FROM PUBLIC;
SQL

for svc in identidad negocio inteligencia marketplace telemetria; do
  var="$(echo "$svc" | tr '[:lower:]' '[:upper:]')_DB_PASSWORD"
  pass="${!var:-${svc}_app}"
  psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" <<-SQL
    DO \$\$ BEGIN
      IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = '${svc}_app') THEN
        CREATE ROLE ${svc}_app LOGIN PASSWORD '${pass}';
      END IF;
    END \$\$;
    CREATE SCHEMA IF NOT EXISTS ${svc} AUTHORIZATION ${svc}_app;
    REVOKE ALL ON SCHEMA ${svc} FROM PUBLIC;
    ALTER ROLE ${svc}_app SET search_path = ${svc}, public;
SQL
done
echo "Roles y esquemas creados"
