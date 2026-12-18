#!/bin/bash
cd "$(dirname "$0")"
read -p "Enter your available Gemini model ID (without models/): " GEMINI_MODEL
read -s -p "Gemini API key (hidden): " GEMINI_API_KEY
echo
export GEMINI_MODEL GEMINI_API_KEY
bash start.sh
