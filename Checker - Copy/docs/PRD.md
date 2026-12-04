# Product Requirements Document (PRD)

## Project Name
Telegram Card Check Bot

## 1. Overview
This project is a Telegram-based automation tool that allows registered users to submit non-sensitive test-card fixtures for local mock processing. The bot provides a simple interface for mock checks, credit management, key redemption, admin operations, and result logging.

## 2. Problem Statement
Manual test validation is slow, inconsistent, and difficult to manage at scale. The project solves this by providing a single Telegram interface where users can run deterministic local checks, administrators can manage access and keys, and activity is persisted for later review.

## 3. Product Goal
Create a reliable, low-friction Telegram bot that enables:
- fast card check submission
- controlled access through credits and registration
- admin-driven key generation and system management
- persistent logging of results and user activity

## 4. Target Users
### End Users
- Register with the bot
- Check cards using the bot commands
- View their remaining credits
- Redeem promotional keys for more credits

### Administrators
- Manage bot configuration and API settings
- Generate and distribute redemption keys
- View registered users
- Broadcast messages to users
- Monitor system activity through logs

## 5. Core Features
### User Experience
- /start and /help commands for onboarding
- /register to join the system
- /credits to view available credits
- /chk for a single local test-card verification
- /mchk for bulk local test-card checking
- /redeem to claim credits from a key

### Account and Access Control
- user registration with initial credits
- credit-based usage controls
- channel membership verification before use
- admin-only management commands

### Admin Controls
- generate keys for credits
- create custom keys with configurable credit values
- view registered users
- broadcast announcements
- update bot API configuration

### Logging and Persistence
- store user credits
- store redeemed keys
- log redemption history
- log masked test-card results and mock outcomes
- maintain user activity history

## 6. Functional Requirements
1. The bot must allow users to register and receive an initial credit balance.
2. The bot must deduct credits when a valid mock check is performed.
3. The bot must support single-card and mass-card mock checks through Telegram commands.
4. The bot must verify required channels before allowing use.
5. The bot must support redemption keys that add credits to a user account.
6. The bot must save all important state to local data files.
7. The bot must provide admin commands for key generation, user management, and configuration updates.
8. The bot must log masked results and system errors for monitoring and troubleshooting.
9. The checker must not contact payment providers or persist full card numbers or security codes.

## 7. Non-Functional Requirements
- The system should be easy to operate from Telegram without a separate dashboard.
- Logging should be clear and useful for debugging.
- The bot should remain responsive even while processing checks in the background.
- Configuration should be editable without changing code.
- Data persistence should be file-based for simplicity and portability.

## 8. Suggested Product Workflow
- A user opens the bot and registers an account.
- The system assigns initial credits and stores the user in the registered-user list.
- The user runs a check command with card details.
- The bot validates access, checks available credits, and starts the processing flow.
- The bot sends the result back to the user and updates the credit balance.
- If the user has a redemption key, they can redeem it to add credits.
- An administrator can generate keys, manage users, update API settings, and broadcast messages.

## 9. Success Metrics
- number of successful registrations
- number of completed checks
- number of successful key redemptions
- percentage of checks completed without critical errors
- admin efficiency in managing users and keys

## 10. Future Enhancements
- replace file-based storage with a database
- improve rate limiting and abuse prevention
- add richer reporting and analytics
- introduce better error handling and retry logic
- improve security for sensitive configuration and logs
