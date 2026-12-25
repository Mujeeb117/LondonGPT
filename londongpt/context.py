"""Limited, deterministic follow-up resolution; no stored server history."""
import re
from .catalog import AREAS, PLACES

LOCATION_TOPICS = {'housing','population','fire','crime','air','weather','food','business','cycling'}
SINGLE_LOCATION = {'crime','air','weather','food','business','cycling'}
PATTERN = re.compile(r'(?<!\w)(?:' + '|'.join(re.escape(x) for x in sorted(set(AREAS)|set(PLACES), key=len, reverse=True)) + r')(?!\w)', re.I)
CANONICAL = {x.casefold():x for x in set(AREAS)|set(PLACES)}

def locations(text):
    return list(dict.fromkeys(CANONICAL[m.group().casefold()] for m in PATTERN.finditer(text or '')))

def resolve(question, previous_question=None, previous=None, category=None):
    """Return (effective question, category override, clarification)."""
    q = question.strip()
    old = previous_question or ''
    old_places, new_places = locations(old), locations(q)
    follow = bool(re.match(r'^(?:what about|how about|and (?:in |near )?)\b', q, re.I) or re.search(r'\b(?:there|those boroughs|these boroughs|same boroughs|same areas)\b', q, re.I))
    cheaper = bool(re.fullmatch(r'which (?:one|borough|area) is (?:cheaper|less expensive)\s*\??', q, re.I))
    if cheaper and not category:
        if previous == 'housing' and len(old_places) > 1 and not re.search(r'\b(?:rent|rental|predict|estimate|valuation|worth|trend|growth|historical|changed)\b|over time', old, re.I):
            return old, 'housing', None
        return q, None, 'Which boroughs and which type of cost would you like to compare?'
    if not follow:
        return q, category, None
    # A location-only follow-up replaces a contiguous list of prior places.
    bare = re.sub(r'^(?:what about|how about|and)\s+(?:(?:in|near)\s+)?', '', q, flags=re.I).strip(' ?.')
    if new_places and PATTERN.fullmatch(bare):
        if previous not in LOCATION_TOPICS or (category and category != previous) or not old_places:
            return q, category, 'What data would you like to see for ' + bare + '?'
        if previous == 'air' and re.search(r'deep learning|neural network|deep model|mlp|custom model|trained model|my model', old, re.I):
            return q, category, 'The trained air model covers its imported station only. Ask for the provider air forecast for ' + bare + ' instead.'
        matches = list(PATTERN.finditer(old))
        start, end = matches[0].start(), matches[-1].end()
        if any(not re.fullmatch(r'\s*(?:(?:,|and|or|&)\s*)+', old[a.end():b.start()], re.I) for a,b in zip(matches,matches[1:])):
            return q, category, 'Please restate the question for ' + bare + '.'
        effective = old[:start] + new_places[0] + old[end:]
        return effective, previous, None
    if new_places:
        return q, category, None
    # Explicit topic + implicit place. Use local router to avoid an extra LLM call.
    from .engine import route
    cleaned = re.sub(r'\b(?:there|those boroughs|these boroughs|same boroughs|same areas)\b', '', q, flags=re.I)
    cleaned = re.sub(r'^(?:what about|how about)\s+', '', cleaned, flags=re.I).strip(' ?.')
    topics = [category] if category else route(cleaned)
    if not topics or any(t not in LOCATION_TOPICS for t in topics):
        return q, category, 'Please specify the London topic and location you want to explore.'
    if not old_places:
        return q, category, 'Which London borough or area do you mean?'
    if len(old_places)>1 and any(t in SINGLE_LOCATION for t in topics):
        return q, category, 'Which location do you mean: ' + ', '.join(old_places) + '?'
    effective = cleaned + ' in ' + ' and '.join(old_places)
    return effective, topics[0] if len(topics)==1 else category, None
