"""Howie: offline keyword retrieval and ELIZA-style reflection, not an LLM."""
from collections import Counter
import json
import math
from pathlib import Path
import re

BASE = Path(__file__).resolve().parent
DATA = BASE / 'assets' / 'wiki.json'
if not DATA.exists():
    DATA = BASE.parent / 'assets' / 'wiki.json'

def plain(text):
    text = re.sub(r'\[\[([^|\]]+)\|([^\]]+)\]\]', r'\2', str(text))
    return text.replace('**', '').replace('[[', '').replace(']]', '')

STOP = set('a an the is are was were what who where when why how do does did of to in on for about tell me please can you your i my it this that with and or from as has have his her their'.split())
def words(text):
    normalize={'rebuilt':'rebuild','rebuilding':'rebuild','created':'create','creates':'create','creating':'create','triggered':'create','trigger':'create','originally':'original'}
    return [normalize.get(w,w) for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP]

class HowieBrain:
    def __init__(self, path=DATA):
        self.data = json.loads(Path(path).read_text())
        self.entries = self.data['entries']
        self.by_id = {e['id']: e for e in self.entries}
        self.turn = 0
        self.last = None
        self.passages=[]
        for entry in self.entries:
            if entry.get('summary'):self.passages.append((entry,plain(entry['summary']),'Overview'))
            for label,value in entry.get('facts',[]):self.passages.append((entry,plain(f'{label}: {value}'),'Quick facts'))
            for section in entry.get('sections',[]):
                for paragraph in section.get('paragraphs',[]):self.passages.append((entry,plain(paragraph),section['heading']))
        frequency=Counter(t for _,p,_ in self.passages for t in set(words(p)))
        self.weights={t:math.log(1+len(self.passages)/(1+n)) for t,n in frequency.items()}

    def search(self, query):
        tokens = words(query)
        if not tokens:
            return self.entries
        ranked = []
        for entry in self.entries:
            title = words(entry['title'])
            body = words(json.dumps(entry, ensure_ascii=False))
            counts = Counter(body)
            score = sum((12 if t in title else 0) + min(counts[t], 4) for t in tokens)
            if query.lower().strip() in entry['title'].lower():
                score += 20
            if score:
                ranked.append((score, entry['title'], entry))
        return [e for _, _, e in sorted(ranked, key=lambda x: (-x[0], x[1]))]

    def answer(self, question):
        self.turn += 1
        lower = question.lower().strip()
        tokens = words(question)
        if not lower:
            return {'text': 'HEEEEY? The keyboard works. You can use it.', 'source': None}
        if lower in {'hi', 'hey', 'hello', 'howie', 'heyyy', 'heeeey'}:
            return {'text': 'HEEEEEY! ITS ME HOWIE. Ask me about Nerith, Barry, the Big Bang, or anyone in the wiki. I brought the whole archive with me.', 'source': None}
        if any(t in lower for t in ['are you real ai', 'are you an ai', 'how do you work', 'are you alive', 'are you sentient']):
            return {'text': 'I am a little offline program: keyword matching, wiki passages, and ELIZA-style replies. No language model, cloud, or secret shark consciousness. Very affordable genius.', 'source': None}
        # Reflect personal statements before looking up lore; "I feel sad" is
        # conversation, not a request to find the word "feel" in a shark article.
        reflection={'i':'you','am':'are','my':'your','me':'you','you':'I','your':'my','was':'were'}
        for pattern,response in [
            (r'^i (?:am|feel) (.+)','What makes you feel {0}?'),
            (r'^i want (.+)','What would change if you had {0}?'),
            (r'^i can\x27t (.+)','What makes {0} difficult right now?'),
            (r'^because (.+)','Is {0} the whole reason, or is there more?'),
            (r'^i remember (.+)','What stands out most about {0}?')]:
            match=re.match(pattern,question,flags=re.I)
            if match:
                reflected=' '.join(reflection.get(w.lower(),w) for w in match.group(1).rstrip('.!?').split())
                return {'text':'HEEEEY. '+response.format(reflected),'source':None}
        aliases={'barry':'barry-the-bear','howie':'widemouth-howie','nerith':'original-civilization','bertha':'bertha','hubert':'hubert','dev':'dev','blueberry':'blueberry-the-bear'}
        identity=re.match(r'^(?:who|what) (?:is|was|are) (.+?)[?.!]*$',lower)
        if identity:
            name=identity.group(1).strip(' ?.!')
            entity=next((e for e in self.entries if name==e['title'].lower()),None)
            entity=entity or self.by_id.get(aliases.get(name,''))
            if entity:
                self.last=entity['id']
                return {'text':'HEEEEY. '+plain(entity.get('summary',''))+'\n\n'+plain(entity['sections'][0]['paragraphs'][0]),'source':entity['id'],'heading':'Overview'}
        if tokens and lower not in {'more','tell me more','continue'}:
            def passage_score(item):
                entry,p,heading=item
                body=set(words(p));title=set(words(entry['title']));head=set(words(heading))
                score=sum(self.weights.get(t,1)*(1.0 if t in body else .24 if t in title else .1 if t in head else 0) for t in set(tokens))
                if lower.startswith('why') and any(w in p.lower() for w in ['because','guilt','reason']):score+=.65
                if len(body)<8:score*=.75
                return score
            ranked=sorted(self.passages,key=passage_score,reverse=True)
            entry,p,heading=ranked[0]
            if passage_score(ranked[0])>1.8 and any(t in set(words(p)) for t in tokens):
                self.last=entry['id']
                return {'text':'According to the wiki. Very official shark paperwork.\n\n'+p,'source':entry['id'],'heading':heading}
        # Only name an article when there is an actual keyword match.
        matches = self.search(question) if tokens else []
        if lower in {'more', 'tell me more', 'continue'} and self.last:
            matches = [self.by_id[self.last]]
        if matches:
            entry = matches[0]
            candidates = [(entry.get('summary', ''), 'Overview')]
            for key, value in entry.get('facts', []):
                candidates.append((f'{key}: {value}', 'Quick facts'))
            for section in entry.get('sections', []):
                candidates.extend((p, section['heading']) for p in section.get('paragraphs', []))
            candidates = [(plain(p), h) for p, h in candidates if p]
            def score(item):
                p, heading = item
                text = words(p)
                return sum(min(text.count(t), 3) + (3 if t in words(heading) else 0) for t in tokens)
            candidates.sort(key=score, reverse=True)
            if candidates and (score(candidates[0]) > 0 or any(t in words(entry['title']) for t in tokens) or self.last == entry['id']):
                self.last = entry['id']
                chosen = candidates[(self.turn - 1) % min(3, len(candidates))] if lower in {'more', 'tell me more', 'continue'} else candidates[0]
                lead = ['HEEEEY, I found this in the archive.', 'According to the wiki. Very official shark paperwork.', 'Let me consult my extremely small brain.'][self.turn % 3]
                return {'text': lead + '\n\n' + chosen[0], 'source': entry['id'], 'heading': chosen[1]}
        reflection = {'i':'you', 'am':'are', 'my':'your', 'me':'you', 'you':'I', 'your':'my', 'was':'were'}
        def reflect(text):
            return ' '.join(reflection.get(w.lower(), w) for w in text.split())
        for pattern, response in [
            (r'^i (?:am|feel) (.+)', 'What makes you feel {0}?'),
            (r'^i want (.+)', 'What would change if you had {0}?'),
            (r'^i can\x27t (.+)', 'What makes {0} difficult right now?'),
            (r'^because (.+)', 'Is {0} the whole reason, or is there more?'),
            (r'^i remember (.+)', 'What stands out most about {0}?'),
        ]:
            match = re.match(pattern, question, flags=re.I)
            if match:
                return {'text': 'HEEEEY. ' + response.format(reflect(match.group(1).rstrip('.!?'))), 'source': None}
        if lower in {'bye', 'goodbye', 'quit'}:
            return {'text': 'BYEEEE. I will be here, taking up almost no RAM.', 'source': None}
        return {'text': [
            'That is outside my little wiki brain. Try a character name, Nerith, the Big Bang, or the power hierarchy.',
            'Tell me more. Is there someone in the Howieverse this reminds you of?',
            'I have no wiki passage for that. What makes it interesting to you?',
        ][self.turn % 3], 'source': None}

if __name__ == '__main__':
    brain = HowieBrain()
    print('Howie: HEEEEY. Offline shark ready. Type /quit to exit.')
    while True:
        try:
            question = input('You: ')
        except (EOFError, KeyboardInterrupt):
            break
        if question == '/quit':
            break
        answer = brain.answer(question)
        print('Howie:', answer['text'])
        if answer['source']:
            print('Wiki:', brain.by_id[answer['source']]['title'])
