import re
from datetime import datetime

def parse_sms(text):
    if not text:
        return None

    text = text.strip()

    # Sent money
    # "Confirmed. Ksh250.00 sent to JOHN DOE 0712345678 on 4/5/26 at 10:23 AM"
    sent = re.search(
        r'Confirmed\.\s*Ksh([\d,]+\.?\d*)\s+sent to\s+(.+?)\s+on\s+(\d+/\d+/\d+)\s+at\s+([\d:]+\s*[APM]+)',
        text, re.IGNORECASE
    )
    if sent:
        return {
            'amount': float(sent.group(1).replace(',', '')),
            'type': 'sent',
            'party': sent.group(2).strip(),
            'date': parse_date(sent.group(3), sent.group(4)),
            'raw_sms': text
        }

    # Received money
    # "Ksh500.00 received from JANE DOE 0798765432 on 4/5/26 at 2:15 PM"
    received = re.search(
        r'Ksh([\d,]+\.?\d*)\s+received from\s+(.+?)\s+on\s+(\d+/\d+/\d+)\s+at\s+([\d:]+\s*[APM]+)',
        text, re.IGNORECASE
    )
    if received:
        return {
            'amount': float(received.group(1).replace(',', '')),
            'type': 'received',
            'party': received.group(2).strip(),
            'date': parse_date(received.group(3), received.group(4)),
            'raw_sms': text
        }

    # Fuliza
    # "You have used Ksh200.00 from Fuliza M-PESA"
    fuliza = re.search(
        r'used\s+Ksh([\d,]+\.?\d*)\s+from\s+Fuliza',
        text, re.IGNORECASE
    )
    if fuliza:
        return {
            'amount': float(fuliza.group(1).replace(',', '')),
            'type': 'fuliza',
            'party': 'Fuliza M-PESA',
            'date': datetime.utcnow(),
            'raw_sms': text
        }

    # Airtime
    # "You bought Ksh50.00 of airtime on 4/5/26 at 9:00 AM"
    airtime = re.search(
        r'bought\s+Ksh([\d,]+\.?\d*)\s+of airtime\s+on\s+(\d+/\d+/\d+)\s+at\s+([\d:]+\s*[APM]+)',
        text, re.IGNORECASE
    )
    if airtime:
        return {
            'amount': float(airtime.group(1).replace(',', '')),
            'type': 'airtime',
            'party': 'Safaricom',
            'date': parse_date(airtime.group(2), airtime.group(3)),
            'raw_sms': text
        }

    # Withdrawal
    # "Confirmed. Ksh1000.00 withdrawn from agent..."
    withdrawal = re.search(
        r'Confirmed\.\s*Ksh([\d,]+\.?\d*)\s+withdrawn.*?on\s+(\d+/\d+/\d+)\s+at\s+([\d:]+\s*[APM]+)',
        text, re.IGNORECASE
    )
    if withdrawal:
        return {
            'amount': float(withdrawal.group(1).replace(',', '')),
            'type': 'withdrawal',
            'party': 'Agent',
            'date': parse_date(withdrawal.group(2), withdrawal.group(3)),
            'raw_sms': text
        }

    return None


def parse_date(date_str, time_str):
    try:
        combined = f"{date_str} {time_str.strip()}"
        for fmt in ['%d/%m/%y %I:%M %p', '%d/%m/%Y %I:%M %p', '%m/%d/%y %I:%M %p']:
            try:
                return datetime.strptime(combined, fmt)
            except:
                continue
    except:
        pass
    return datetime.utcnow()