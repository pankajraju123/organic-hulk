#!/usr/bin/env bash
# Regenerate the Dart API client from backend/openapi.json (SOT §4 "OpenAPI alignment").
# Never hand-edit packages/storefront_api; change the backend, then run this.
# Needs Java (OpenAPI Generator) and Node (npx) on the dev machine; the output is committed.
set -euo pipefail
cd "$(dirname "$0")/.."
npx --yes @openapitools/openapi-generator-cli@2.44.1 generate \
  -i ../backend/openapi.json -g dart-dio -o packages/storefront_api \
  --additional-properties=pubName=storefront_api,pubLibrary=storefront_api,serializationLibrary=json_serializable
cd packages/storefront_api
flutter pub get
dart run build_runner build --delete-conflicting-outputs
