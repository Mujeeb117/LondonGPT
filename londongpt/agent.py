"""Bounded, read-only research report planner and executor."""
import re
from .catalog import PLACES

TOPICS = {
    'housing': ('Median property sale prices', True),
    'population': ('Population estimates', True),
    'fire': ('Historical fire response times', True),
    'crime': ('Reported crime categories near', False),
    'air': ('PM2.5 forecast today in', False),
    'weather': ('Weather forecast today in', False),
    'food': ('Food hygiene ratings in', False),
    'business': ('Food business types in', False),
    'cycling': ('Bike dock availability near', False),
}
ALIASES = {'property':'housing', 'air quality':'air', 'food hygiene':'food',
           'food business':'business', 'fire response':'fire', 'bikes':'cycling'}
GUIDE = ('Use Research report: housing, population, crime in Camden and Newham. '
         'Choose one to three topics (housing, population, fire, crime, air, weather, '
         'food, business, cycling) and one or two named London boroughs. '
         'Reports use default available periods; ask ordinary questions for other filters.')


def plan(question):
    """Accept an explicit, deliberately limited report grammar."""
    match = re.fullmatch(r'research report:\s*(.+?)\s+in\s+(.+?)\s*[?.]?', question.strip(), re.I)
    if not match:
        raise ValueError(GUIDE)
    topic_text, place_text = match.groups()
    topics = [ALIASES.get(t.strip().casefold(), t.strip().casefold())
              for t in re.split(r'\s*,\s*|\s+and\s+', topic_text, flags=re.I)]
    topics = list(dict.fromkeys(topics))
    if not 1 <= len(topics) <= 3 or any(t not in TOPICS for t in topics):
        raise ValueError(GUIDE)
    names = {name.casefold(): name for name in PLACES}
    # Match whole borough names first, including names containing 'and'.
    pattern = '|'.join(re.escape(n) for n in sorted(names, key=len, reverse=True))
    matches = list(re.finditer(r'(?<!\w)(?:'+pattern+r')(?!\w)', place_text, re.I))
    if not matches or place_text[:matches[0].start()].strip() or place_text[matches[-1].end():].strip():
        raise ValueError(GUIDE)
    if any(not re.fullmatch(r'\s*(?:,\s*(?:and\s+)?|and\s+)\s*', place_text[a.end():b.start()], re.I)
           for a,b in zip(matches,matches[1:])):
        raise ValueError(GUIDE)
    places = list(dict.fromkeys(names[m.group().casefold()] for m in matches))
    if not 1 <= len(places) <= 2:
        raise ValueError(GUIDE)
    tasks = []
    for topic in topics:
        prefix, grouped = TOPICS[topic]
        for locations in ([places] if grouped else [[p] for p in places]):
            scope = ' and '.join(locations)
            query = prefix + (' in ' if grouped else ' ') + scope
            tasks.append({'category':topic,'locations':locations,'question':query})
    assert len(tasks) <= 6
    return tasks


def run(question, mode, use_llm=False):
    from . import engine
    from .insights import insights
    try:
        tasks = plan(question)
    except ValueError as exc:
        return {'question':question,'mode':mode,'router':'bounded research planner',
                'results':[],'message':str(exc)}
    results, steps = [], []
    for task in tasks:
        k, q = task['category'], task['question']
        scope = ' and '.join(task['locations'])
        try:
            r = engine.answer(k, q, mode)
        except (ValueError, KeyError, TypeError, IndexError, StopIteration, OverflowError) as exc:
            r = engine.result(k,mode,str(exc) if isinstance(exc,ValueError) else
                              'Provider schema changed or data was incomplete.',
                              notes=['No result fabricated.'],error=True)
        r['title'] += ' — ' + scope
        r['research_scope'] = scope
        r['summary'] = scope + ': ' + r['summary']
        r['insights'] = insights(r)
        if k == 'crime':
            r['notes'].append('Separate representative-point incident counts are not comparable borough crime rates.')
        results.append(r)
        steps.append({**task,'status':'unavailable' if r.get('error') else 'returned'})
    available = sum(not r.get('error') for r in results)
    response = {'question':question,'mode':mode,'router':'bounded research planner',
                'research_plan':steps,'results':results,
                'message':f'Research report: {available}/{len(tasks)} tasks returned results. '
                + ('Synthetic demonstration only. ' if mode=='demo' else '')
                + 'Sources may cover different periods and geographies; no overall safety ranking.'}
    if use_llm and available:
        from .generative import synthesize
        prompt = (question + '\nExplain the independent research results, including differing '
                  'time periods and geographical coverage. Never rank safety or compare point crime counts as borough rates.')
        response['ai_answer'],response['ai_status'] = synthesize(prompt,results,mode)
    return response
