# Meowgram

An original Android messenger project with a dark navy interface and cyan-blue accents.

## Current milestone

This first milestone is the Android UI foundation:
- Chat list and search field
- Conversation screen mockup
- Profile screen
- Bottom navigation
- Android APK build workflow

The current screens use sample content. Real accounts, message delivery, media storage, calls, moderation, Stars, Premium, gifts, collectibles and the owner console require backend services and will be implemented in later milestones. Do not use this prototype for real or sensitive conversations.

## Build

Push to `main` or run the **Build Meowgram APK** workflow manually in GitHub Actions. Download the generated `meowgram-debug-apk` artifact from the workflow run.

## Security

Owner-console access must be enforced by the server with role-based authorization and securely stored credentials. Never put admin passwords, signing keys, API secrets or private tokens in the Android app or repository.
