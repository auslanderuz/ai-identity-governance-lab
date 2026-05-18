#!/usr/bin/env bash

echo
echo "=============================="
echo "Docker Containers"
echo "=============================="
docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"

echo
echo "=============================="
echo "Role Discovery Summary"
echo "=============================="
curl -s http://localhost:8010/roles/summary | python3 -m json.tool

echo
echo "=============================="
echo "Unity Catalog"
echo "=============================="
curl -s http://localhost:8085/api/2.1/unity-catalog/catalogs | python3 -m json.tool

echo
echo "=============================="
echo "Ollama Models"
echo "=============================="
curl -s http://localhost:11434/api/tags | python3 -m json.tool

echo
echo "=============================="
echo "Main URLs"
echo "=============================="

echo "Keycloak:              http://localhost:8080"
echo "Unity Catalog UI:      http://localhost:3005"
echo "Unity Catalog API:     http://localhost:8085"
echo "Role Discovery UI:     http://localhost:8510"
echo "UC AI Portal:          http://localhost:8520"
echo "Role Discovery API:    http://localhost:8010/docs"

echo
