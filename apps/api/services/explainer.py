"""Expose only reviewed text. Gemini can select a glossary entry for a fixed topic."""
import os
import httpx

NOTES = {
    'score': 'XGBoost scores a synthetic label. The saved cutoff separates model classes. The score is not a calibrated probability of disease.',
    'measurements': 'The model uses FEV1 in litres and peak flow in litres per minute. It also compares each with a project reference formula. These ratios are experimental.',
    'environment': 'Weather appears separately. The model uses a fixed pollution scenario because its training index has no conversion from measured PM2.5.',
    'anomaly': 'Isolation Forest compares four inputs with a simulated reference sample. A flag identifies an unusual combination, not an emergency.',
}


async def explain(query):
    topics = [k for k, terms in {
        'measurements': ('measurement', 'fev', 'pef', 'flow'),
        'environment': ('environment', 'pollution', 'weather'),
        'anomaly': ('anomal', 'flag', 'outlier')
    }.items() if any(t in query.lower() for t in terms)] or ['score']
    topic = topics[0]
    key = os.getenv('GEMINI_API_KEY')
    if key and len(topics) > 1:
        try:
            async with httpx.AsyncClient(timeout=5) as client:
                result = await client.post(
                    'https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent',
                    headers={'x-goog-api-key': key},
                    json={'contents': [{'parts': [{'text': 'Pick the most useful starting topic for a respiratory research glossary. '
                            'Return just one of these keys: ' + ', '.join(topics)}]}]})
                result.raise_for_status()
                choice = result.json()['candidates'][0]['content']['parts'][0]['text']
                if isinstance(choice, str) and choice.strip() in topics:
                    return 'Gemini-assisted glossary · ' + NOTES[choice.strip()]
        except (httpx.HTTPError, ValueError, KeyError, IndexError, TypeError):
            pass
    return 'Local glossary · ' + NOTES[topic]
