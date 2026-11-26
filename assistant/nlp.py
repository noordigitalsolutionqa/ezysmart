import re
from decimal import Decimal


def normalize(message):

    return ' '.join(
        str(message or '').lower().strip().split()
    )[:500]


def contains_phrase(message, phrase):

    return bool(
        re.search(
            r'(?<!\w)' + re.escape(phrase) + r'(?!\w)',
            message
        )
    )


def extract_budget(message):

    message = message.replace(',', '')

    patterns = [
        r'(?:under|below|within|upto|up to|less than|budget)\s*(?:of\s*)?(?:₹|rs\.?|inr)?\s*(\d+(?:\.\d{1,2})?)',
        r'(?:₹|rs\.?|inr)\s*(\d+(?:\.\d{1,2})?)',
        r'(\d+(?:\.\d{1,2})?)\s*(?:rupees|rs)\b'
    ]

    for pattern in patterns:

        match = re.search(pattern, message)

        if match:

            value = Decimal(match.group(1))

            if 0 < value <= 100000000:
                return value

    return None


def detect_intent(message):

    intents = {

        'order': [
            'track order',
            'my order',
            'order status',
            'where is my order',
            'order evide',
            'mera order'
        ],

        'payment': [
            'payment',
            'cash on delivery',
            'cod',
            'upi',
            'pay online'
        ],

        'shipping': [
            'shipping',
            'delivery charge',
            'delivery time',
            'shipping cost',
            'free delivery'
        ],

        'returns': [
            'return',
            'refund',
            'exchange',
            'cancel order'
        ],

        'cart': [
            'my cart',
            'shopping bag',
            'show cart',
            'view cart'
        ],

        'support': [
            'customer support',
            'customer care',
            'contact support',
            'talk to human'
        ],

        'greeting': [
            'hello',
            'hi',
            'hey',
            'namaste',
            'namaskaram'
        ]
    }

    for intent, phrases in intents.items():

        if any(
            contains_phrase(message, phrase)
            for phrase in phrases
        ):
            return intent

    return 'shopping'


def extract_keywords(message):

    message = re.sub(
        r'(?:under|below|within|upto|up to|less than|budget)\s*(?:of\s*)?(?:₹|rs\.?|inr)?\s*\d+(?:\.\d+)?',
        ' ',
        message
    )

    message = re.sub(
        r'(?:₹|rs\.?|inr)\s*\d+(?:\.\d+)?',
        ' ',
        message
    )

    stopwords = {
        'i', 'me', 'my', 'a', 'an', 'the',
        'want', 'need', 'show', 'find', 'please',
        'give', 'suggest', 'recommend', 'some',
        'for', 'with', 'and', 'buy', 'looking',
        'products', 'product', 'something',
        'can', 'you', 'have', 'do', 'is',
        'available', 'under', 'below', 'budget',
        'within', 'rupees', 'rs', 'inr',
        'cheap', 'affordable', 'best',
        'gift', 'gifts', 'items', 'item'
    }

    words = re.findall(r'[\w-]+', message)

    keywords = [
        word for word in words
        if word not in stopwords
        and not word.isdigit()
    ]

    return ' '.join(keywords[:8])
