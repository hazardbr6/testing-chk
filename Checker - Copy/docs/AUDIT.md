## AUDIT: bot2.py Code & Files Usage

### **DATA FILES ACTUALLY USED:**
✅ credits.json - Store user balances
✅ registered_users.txt - Track registered users
✅ keys.json - Store one-time redemption keys
✅ redeem_log.txt - Log key redemptions
✅ user_credits.txt - Append credit transactions
✅ admins.txt - Store admin user IDs
✅ proxies.txt - Source proxy list (user provides)
✅ proxies_live.txt - Healthy proxies after check
✅ proxies_dead.txt - Dead proxies (for reference)
✅ bot2_config.json - Store configuration
✅ bot2_api_links.txt - Store API URLs
✅ results.json - Store all card check results
✅ results.txt - Text log of results
✅ approved_cards.txt - Log of approved cards
✅ user_history.json - Per-user card check history

### **DEAD CODE / FILES TO REMOVE:**
❌ 150.txt, 500.txt - Legacy tier system (replaced by keys.json)
❌ silver_members.txt, gold_members.txt - Legacy tier members
❌ broadcast.json - Never used
❌ SPECIAL_150_FILE, SPECIAL_500_FILE variables
❌ write_tier_members(), load_tier_members() - Never called
❌ add_special_user(), remove_special_user(), list_special_users() - Moved to admin.py
❌ apply_special_credits() - Called but does nothing now
❌ test_*.py files - Should be in separate test/ folder

### **UNUSED FUNCTIONS:**
❌ resolve_target_member() - Never called
❌ write_special_ids() - Never called
❌ resolve_target_id() - Never called

### **KEY FLOWS ACTUALLY USED:**
✅ /chk (single card check) → process_card_task() → send results
✅ /mchk (mass check) → process_mass_check() → broadcast results
✅ /credits (show balance)
✅ /redeem (redeem a key)
✅ /start, /help (show UI)
✅ callback handlers for keyboard buttons
✅ membership verification (channels)
✅ background card processing with ThreadPoolExecutor

### **WHAT TO KEEP:**
- Core handlers: /start, /help, /chk, /mchk, /redeem, /credits, /register
- Card processing: run_automated_process(), process_single_card(), process_card_task(), process_mass_check()
- Credit system: load_credits, spend_credits, get_balance, redeem_key
- Key system: load_keys, save_keys, redeem_key
- Proxy management: load_proxies, pick_proxy, format_proxy
- User registration: register_user, load_registered_users
- Logging: log_check (results, approved, history)
- Telegram API: send_message, handle_command, handle_callback_query
- Decorators: require_balance, require_channels

### **LOGGING TO ADD:**
1. INFO: User action start (e.g., "User 123 started /chk with card XXXX")
2. DEBUG: API request/response (Stripe, BIN lookup, Telegram)
3. ERROR: Failed card checks, API errors, permission denied
4. INFO: Credit transactions (spend, redeem, balance)
5. INFO: Approved cards found
6. ERROR: Configuration issues

