def categorize(transaction):
    if not transaction:
        return 'Other'

    party = (transaction.get('party') or '').lower()
    ttype = (transaction.get('type') or '').lower()

    # Airtime & Data
    if ttype == 'airtime':
        return 'Airtime & Data'
    if any(k in party for k in ['safaricom', 'airtel', 'telkom', 'faiba']):
        return 'Airtime & Data'

    # Fuliza
    if ttype == 'fuliza':
        return 'Loans & Debt'
    if 'fuliza' in party:
        return 'Loans & Debt'

    # Food
    if any(k in party for k in ['naivas', 'carrefour', 'quickmart', 'cleanshelf',
                                  'java', 'kfc', 'chicken', 'pizza', 'burger',
                                  'restaurant', 'food', 'cafe', 'mama', 'mkokoteni']):
        return 'Food'

    # Transport
    if any(k in party for k in ['uber', 'bolt', 'little', 'matatu', 'bus',
                                  'transit', 'transport', 'fuel', 'petrol',
                                  'shell', 'total', 'rubis', 'kenol']):
        return 'Transport'

    # Bills
    if any(k in party for k in ['kplc', 'kenya power', 'nairobi water', 'dstv',
                                  'zuku', 'startimes', 'rent', 'landlord']):
        return 'Bills'

    # Shopping
    if any(k in party for k in ['jumia', 'kilimall', 'masoko', 'shop',
                                  'store', 'market', 'mall']):
        return 'Shopping'

    # Withdrawal
    if ttype == 'withdrawal':
        return 'Withdrawal'

    # Received
    if ttype == 'received':
        return 'Income'

    return 'Transfer'