#!/bin/sh
vault secrets enable -path=secret kv-v2
vault kv put secret/that-record \
    SECRET_KEY="7453839865" \
    SERVER_NAME="127.0.0.1" \
    SQLALCHEMY_DATABASE_URI="mysql+pymysql://avnadmin:AVNS_-epCjblUpmgvSMG_nqt@that-record-adampatchettmccrea-615a.e.aivencloud.com:16458/defaultdb" \
    DB_USER="avnadmin" \
    DB_PASS="AVNS_-epCjblUpmgvSMG_nqt" \
    DB_HOST="that-record-adampatchettmccrea-615a.e.aivencloud.com" \
    DB_PORT="16458" \
    DB_NAME="defaultdb"