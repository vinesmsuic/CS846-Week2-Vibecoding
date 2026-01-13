#!/bin/bash

# Base URL of the API
BASE_URL="http://127.0.0.1:8000"

# Test user credentials
USERNAME="testuser"
EMAIL="testuser@example.com"
PASSWORD="password123"

# Register a user
echo "Registering user..."
curl -X POST "$BASE_URL/register" -H "Content-Type: application/json" -d '{"username": "'$USERNAME'", "email": "'$EMAIL'", "password": "'$PASSWORD'"}'

echo "\n"

# Login the user
echo "Logging in user..."
LOGIN_RESPONSE=$(curl -X POST "$BASE_URL/login" -H "Content-Type: application/json" -d '{"username": "'$USERNAME'", "password": "'$PASSWORD'"}')
ACCESS_TOKEN=$(echo $LOGIN_RESPONSE | jq -r '.access_token')

echo "\n"

# Create a post
echo "Creating a post..."
POST_CONTENT="This is a test post."
curl -X POST "$BASE_URL/posts" -H "Content-Type: application/json" -H "Authorization: Bearer $ACCESS_TOKEN" -d '{"content": "'$POST_CONTENT'"}'

echo "\n"

# Get posts
echo "Fetching posts..."
curl -X GET "$BASE_URL/posts"

echo "\n"