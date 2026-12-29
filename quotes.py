import requests
import random
random_number = random.randint(0, 200)

def get_quotes():
    quotes = []

    response = requests.get('https://dummyjson.com/quotes',params={'limit':15 , "skip":random_number})
    results = response.json()

    for quote in results['quotes']:
        quotes.append(quote['quote'])
    return quotes
