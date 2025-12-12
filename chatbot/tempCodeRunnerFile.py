 ============================================
    # HANDLE QUICK REPLY BUTTONS FIRST (TARUH DI AWAL chat())
    # ============================================
    message_lower = message.lower()
    
    if message_lower in QUICK_REPLY_MAP:
        intent_type = QUICK_REPLY_MAP[message_lower]
        print(f"🔘 Quick Reply: '{message}' -> Intent: {intent_type}")
        intent_result = {
            'intent': intent_type,
            'confidence': 1.0,
            'text': message
        }
        response = handle_nlp_intent(intent_result, session)
        if response:
            return jsonify(resp