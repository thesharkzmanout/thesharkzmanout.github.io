#!/usr/bin/python3
"""Small GTK reader and offline Howie chatbot for Lubuntu."""
import sys
import subprocess
from pathlib import Path
import gi
gi.require_version('Gtk', '3.0')
from gi.repository import Gtk, GdkPixbuf
from brain import DATA, HowieBrain, plain
import json

def paragraphs(entry):
    chunks = [entry.get('subtitle', ''), entry.get('summary', '')]
    chunks.extend('{} — {}'.format(*fact) for fact in entry.get('facts', []))
    for section in entry.get('sections', []):
        chunks.extend([section['heading']] + section.get('paragraphs', []))
    return '\n\n'.join(plain(chunk) for chunk in chunks if chunk)

def scroll(child):
    area = Gtk.ScrolledWindow()
    area.add(child)
    return area

def reader():
    data = json.loads(DATA.read_text())
    pages = [(e['title'], paragraphs(e), e.get('image')) for e in data['entries']]
    for author, posts in data['blogs'].items():
        for p in posts:
            pages.append((p['title'], author.title() + ' • House blog\n\n' +
                          '\n\n'.join(plain(x) for x in p['paragraphs']), None))
    for r in data['releases']:
        tracks = [t if isinstance(t,str) else t.get('title','') for t in r['tracks']]
        pages.append((r['title'], '\n'.join([r['type'],r['dateLabel'],', '.join(r['artists']),r['runtime'],''] + tracks), r.get('image')))
    box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8, margin=12)
    search = Gtk.SearchEntry(placeholder_text='Search titles in the offline archive')
    box.pack_start(search, False, False, 0)
    pane = Gtk.Paned()
    box.pack_start(pane, True, True, 0)
    model = Gtk.ListStore(str,int)
    tree = Gtk.TreeView(model=model)
    tree.append_column(Gtk.TreeViewColumn('Howie Wiki', Gtk.CellRendererText(), text=0))
    pane.pack1(scroll(tree),False,False)
    pane.set_position(235)
    body=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=10,margin=12)
    photo=Gtk.Image()
    body.pack_start(photo,False,False,0)
    text=Gtk.Label(xalign=0, selectable=True, wrap=True)
    text.set_max_width_chars(70)
    body.pack_start(text,False,False,0)
    pane.pack2(scroll(body),True,False)
    def display(selection):
        m,row=selection.get_selected()
        photo.clear()
        if row is None:
            text.set_text('No matching pages.')
            return
        title,content,image=pages[m[row][1]]
        text.set_text(title+'\n\n'+content)
        if image:
            path=DATA.parent/'wiki-images'/image
            if path.is_file():
                try: photo.set_from_pixbuf(GdkPixbuf.Pixbuf.new_from_file_at_scale(str(path),300,145,True))
                except Exception: pass
    def refill(*args):
        model.clear()
        query=search.get_text().casefold()
        for i,page in enumerate(pages):
            if query in page[0].casefold(): model.append([page[0],i])
        if len(model): tree.get_selection().select_path(0)
    search.connect('search-changed',refill)
    tree.get_selection().connect('changed',display)
    refill()
    return box

def chat():
    brain=HowieBrain()
    box=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=8,margin=12)
    log=Gtk.TextView(editable=False, cursor_visible=False, wrap_mode=Gtk.WrapMode.WORD_CHAR)
    buf=log.get_buffer()
    buf.set_text('Howie: HEEEEY. Ask me about Barry, Nerith or the Big Bang.\n')
    box.pack_start(scroll(log),True,True,0)
    entry=Gtk.Entry(placeholder_text='Type a question and press Enter')
    box.pack_start(entry,False,False,0)
    def reply(_):
        q=entry.get_text().strip()
        if not q:return
        answer=brain.answer(q)
        source=answer.get('source')
        suffix='\nWiki • '+brain.by_id[source]['title'] if source else ''
        buf.insert(buf.get_end_iter(),'\nYou: '+q+'\nHowie: '+answer['text']+suffix+'\n')
        log.scroll_to_iter(buf.get_end_iter(),0,False,0,1)
        entry.set_text('')
    entry.connect('activate',reply)
    return box

def welcome():
    box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12, margin=18)
    photo = Gtk.Image.new_from_pixbuf(GdkPixbuf.Pixbuf.new_from_file_at_scale(
        str(DATA.parent / 'howie-workstation.jpg'), 620, 230, True))
    box.pack_start(photo, False, False, 0)
    title = Gtk.Label(label='HowieOs 2.0 • Nerith Night')
    title.set_markup('<span size="x-large" weight="bold">HowieOs 2.0 • Nerith Night</span>')
    box.pack_start(title, False, False, 0)
    text = Gtk.Label(label='A Lubuntu 26.04.1 LTS remix with a very small shark brain.\n'
                     'Wiki and chat work offline. Updates and extra firmware need internet.',
                     wrap=True, justify=Gtk.Justification.CENTER)
    box.pack_start(text, False, False, 0)
    row = Gtk.Box(spacing=5, homogeneous=True)
    box.pack_start(row, False, False, 0)
    actions = [
        ('Howie Wiki', ['/usr/bin/python3', __file__, 'wiki']),
        ('Howie AI', ['/usr/bin/python3', __file__, 'chat']),
        ('Studio', ['howie-studio']),
        ('Steam', ['howie-steam']),
        ('Network check', ['gtk-launch', 'howie-network']),
        ('Install', ['sudo', '/usr/bin/calamares-launch-normal'])
    ]
    for label, command in actions:
        button = Gtk.Button(label=label)
        button.connect('clicked', lambda _, args=command: subprocess.Popen(args))
        if label == 'Install' and not Path('/usr/bin/calamares-launch-normal').exists():
            button.set_sensitive(False)
            button.set_tooltip_text('Installation is available in the live USB session.')
        row.pack_start(button, True, True, 0)
    box.pack_start(Gtk.Label(label='Try the live desktop first. The installer lets you review disk changes.'),
                   False, False, 0)
    return box

if __name__ == '__main__':
    kind = sys.argv[1] if len(sys.argv) > 1 else 'welcome'
    titles = {'chat': 'Howie AI', 'wiki': 'Howie Wiki', 'welcome': 'Welcome to HowieOs'}
    builders = {'chat': chat, 'wiki': reader, 'welcome': welcome}
    window = Gtk.Window(title=titles.get(kind, titles['welcome']))
    window.set_default_size(720, 500)
    window.add(builders.get(kind, welcome)())
    window.connect('destroy', Gtk.main_quit)
    window.show_all()
    Gtk.main()
