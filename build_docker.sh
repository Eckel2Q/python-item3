#!/bin/bash
NAMESPACE="${1:-codebase_b1001_app}"
docker build -t "$NAMESPACE" .
