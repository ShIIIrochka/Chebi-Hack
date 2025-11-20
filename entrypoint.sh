#!/bin/sh

aerich migrate
aerich upgrade
uvicorn src.main:app --host ${APP_HOST} --port ${APP_PORT} --workers ${APP_WORKERS}