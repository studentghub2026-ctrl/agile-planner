from pathlib import Path
import html, math
import cairosvg
P=Path(__file__).parent
class Fig:
 def __init__(self,w,h):
  self.w=w;self.h=h;self.a=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><defs><marker id="arr" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0 0L8 4L0 8" fill="none" stroke="#222"/></marker><marker id="solid" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0 0L8 4L0 8Z" fill="#222"/></marker></defs><rect width="100%" height="100%" fill="white"/>']
 def rect(self,x,y,w,h,r=0,fill='white',stroke='#222',sw=1.4):self.a.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
 def text(self,x,y,s,size=16,anchor='middle',bold=False):
  for i,t in enumerate(s.split('\n')):self.a.append(f'<text x="{x}" y="{y+i*(size+4)}" text-anchor="{anchor}" font-family="DejaVu Sans" font-size="{size}" font-weight="{700 if bold else 400}" fill="#171717">{html.escape(t)}</text>')
 def line(self,pts,arrow=False,dash=False,solid=False):self.a.append(f'<polyline points="{" ".join(f"{x},{y}" for x,y in pts)}" fill="none" stroke="#222" stroke-width="1.5" {"stroke-dasharray=\"6 4\"" if dash else ""} {("marker-end=\"url(#solid)\"" if solid else "marker-end=\"url(#arr)\"") if arrow else ""}/>')
 def box(self,x,y,w,h,s,r=0,fill='white',size=15):self.rect(x,y,w,h,r,fill);self.text(x+w/2,y+h/2-(len(s.split('\n'))-1)*(size+4)/2+size*.35,s,size)
 def circ(self,x,y,r=12,fill='white',sw=1.5):self.a.append(f'<circle cx="{x}" cy="{y}" r="{r}" stroke="#222" stroke-width="{sw}" fill="{fill}"/>')
 def diamond(self,x,y,w=50,h=50):self.a.append(f'<polygon points="{x},{y-h/2} {x+w/2},{y} {x},{y+h/2} {x-w/2},{y}" fill="white" stroke="#222" stroke-width="1.5"/>')
 def save(self,name):
  s=''.join(self.a)+'</svg>'; (P/(name+'.svg')).write_text(s,encoding='utf-8');cairosvg.svg2png(bytestring=s.encode(),write_to=str(P/(name+'.png')),scale=2)
# WBS
f=Fig(900,395);f.box(260,12,380,50,'Agile-планировщик',fill='#eeeeee',size=19);f.line([(450,62),(450,85),(75,85),(75,108)]);f.line([(450,85),(825,85),(825,108)]);
heads=['1. Изучение\nпредметной области','2. Сбор и анализ\nтребований','3. Разработка\nТЗ','4. Проектирование','5. Реализация','6. Внедрение']; details=[['1.1 Анализ\nличных задач','1.2 Анализ\nAgile-подхода'],['2.1 Сценарии','2.2 Требования'],['3.1 Функции','3.2 Приемка'],['4.1 UML и БД','4.2 Прототип'],['5.1 API и БД','5.2 Интерфейс'],['6.1 Тесты','6.2 Пилот и\nсопровождение']]
for i in range(6):
 x=4+i*150;cx=x+71;f.line([(cx,85),(cx,108)]);f.box(x,108,142,64,heads[i],size=12);f.line([(cx,172),(cx,191),(x+9,191),(x+9,321)]);
 for j in range(2):
  y=210+j*82;f.line([(x+9,y+27),(x+22,y+27)]);f.box(x+22,y,120,54,details[i][j],size=12)
f.save('01_wbs')
# BPMN 2.0: one pool and two lanes, sequence flows and exclusive gateway.
f=Fig(940,375);f.rect(8,12,924,350);f.rect(8,12,94,350,fill='#eeeeee');f.line([(102,185),(932,185)]);f.text(54,89,'Пользо-\nватель',15);f.text(54,265,'Плани-\nровщик',15)
f.circ(125,86,11);f.box(148,58,120,56,'Записать\nзадачу',9,size=13);f.box(300,58,120,56,'Выбрать\nв спринт',9,size=13);f.box(485,58,120,56,'Выполнить\nзадачу',9,size=13);f.box(755,58,150,56,'Закрыть спринт;\nретроспектива',9,size=12)
f.box(148,235,120,60,'Сохранить\nв бэклог',9,size=13);f.box(300,235,120,60,'Проверить\nспринт и WIP',9,size=13);f.diamond(458,265,40,40);f.text(458,235,'Допуск?',11);f.text(458,269,'×',17);f.box(510,235,135,60,'Перевести\nв «Готово»',9,size=13);f.box(755,235,150,60,'Записать итог;\nвернуть остаток',9,size=12);f.circ(920,265,9,sw=3)
for pts in [[(136,86),(148,86)],[(208,114),(208,235)],[(268,265),(284,265),(284,86),(300,86)],[(360,114),(360,235)],[(420,265),(438,265)],[(478,265),(489,265),(489,135),(545,135),(545,114)],[(605,86),(680,86),(680,208),(577,208),(577,235)],[(645,265),(706,265),(706,86),(755,86)],[(830,114),(830,235)],[(905,265),(911,265)],[(458,285),(458,323),(286,323),(286,130),(360,130),(360,114)]]:f.line(pts,True,solid=True)
f.text(485,250,'да',11,'start');f.text(385,341,'нет: изменить выбор',12);f.save('02_bpmn')
# components
f=Fig(850,320);f.box(22,40,205,115,'«component»\nИнтерфейс\nHTML / CSS / JS',size=17);f.box(320,40,210,115,'«component»\nHTTP API\nHandler',size=17);f.box(623,40,205,115,'«component»\nЛогика\nPlanner',size=17);f.box(623,218,205,78,'«component»\nSQLite / schema.sql',size=15);f.line([(227,98),(320,98)],True,True);f.text(274,83,'JSON',13);f.line([(530,98),(623,98)],True,True);f.text(577,83,'вызов',13);f.line([(725,155),(725,218)],True,True);f.text(740,194,'SQL',13,'start');f.save('03_components')
# ER
f=Fig(900,390)
def entity(f,x,y,w,title,fields):
 h=37+len(fields)*24;f.rect(x,y,w,h);f.rect(x,y,w,35,fill='#eeeeee');f.text(x+w/2,y+23,title,16,bold=True);f.text(x+10,y+55,'\n'.join(fields),14,'start');return h
entity(f,15,35,270,'SPRINT',['PK id : INTEGER','title : TEXT','start_date : TEXT','end_date : TEXT','state : TEXT']);entity(f,360,15,290,'TASK',['PK id : INTEGER','title, description : TEXT','priority, due_date : TEXT','estimate : INTEGER','status : TEXT','FK sprint_id : INTEGER?','created_at, completed_at']);entity(f,15,240,270,'REVIEW',['PK id; FK sprint_id (UQ)','note : TEXT','total, done : INTEGER','closed_at : TEXT']);f.line([(285,106),(360,106)]);f.text(300,94,'0..1',13);f.text(343,94,'0..*',13);f.line([(150,192),(150,240)]);f.text(165,208,'1',13,'start');f.text(165,235,'0..1',13,'start');f.text(681,77,'PK — ключ\nFK — внешний ключ\nUQ — уникальность\n? — допускает NULL',13,'start');f.save('04_er')
# class diagram
f=Fig(900,420)
def cls(x,y,w,name,attrs,methods):
 h=32+(len(attrs)+len(methods))*20+16;f.rect(x,y,w,h);f.text(x+w/2,y+21,name,16,bold=True);f.line([(x,y+32),(x+w,y+32)]);f.text(x+9,y+49,'\n'.join(attrs),13,'start');sep=y+32+len(attrs)*20+6;f.line([(x,sep),(x+w,sep)]);f.text(x+9,sep+17,'\n'.join(methods),13,'start');return h
cls(315,10,270,'Planner',['- path : Path'],['+ create_task(data) : int','+ start_sprint(data) : int','+ move_task(id, target)','+ close_sprint(note)','+ snapshot() : dict','+ export_csv() : bytes']);cls(12,245,270,'Task',['- id : int; title : str','- description, priority, due_date','- estimate : int; status : str','- sprint_id : int?; timestamps'],['«entity»']);cls(330,245,240,'Sprint',['- id : int; title : str','- start_date, end_date','- state : str'],['«entity»']);cls(618,245,270,'Review',['- id, sprint_id : int','- note : str; closed_at','- total, done : int'],['«entity»']);
for cx in [147,450,753]:f.line([(450,198),(450,215),(cx,215),(cx,245)],True,True)
f.line([(282,340),(330,340)]);f.text(287,329,'0..*',11,'start');f.text(326,356,'0..1',11,'end');f.line([(570,340),(618,340)]);f.text(575,329,'1',11,'start');f.text(614,356,'0..1',11,'end');f.save('05_classes')
# state
f=Fig(900,290);f.circ(27,125,9,'#222');states=[('Бэклог',70),('К выполнению',275),('В работе',480),('Готово',685)];
for s,x in states:f.box(x,98,150,54,s,14,size=16)
f.line([(36,125),(70,125)],True,solid=True)
for i,(lab,back) in enumerate([('включить в спринт','исключить'),('начать [WIP < 3]','отложить'),('завершить','возобновить')]):
 x=states[i][1];nx=states[i+1][1];f.line([(x+150,110),(nx,110)],True);f.text((x+150+nx)/2,80,lab,11);f.line([(nx,140),(x+150,140)],True);f.text((x+150+nx)/2,169,back,11)
f.line([(350,152),(350,224),(145,224),(145,152)],True);f.line([(555,152),(555,224),(350,224)],False);f.text(350,249,'закрытие спринта: незавершенные задачи возвращаются в бэклог',13);f.line([(760,152),(760,225),(850,225)],True);f.circ(865,225,12);f.circ(865,225,7,'#222');f.text(770,205,'закрытие: архив',12);f.save('06_states')
# sequence
f=Fig(900,515);xs=[86,320,555,805];names=['Пользователь','Веб-интерфейс','Handler / Planner','SQLite'];
for x,n in zip(xs,names):f.box(x-77,10,154,42,n,size=14);f.line([(x,52),(x,502)],dash=True)
def msg(a,b,y,s,ret=False):f.line([(xs[a],y),(xs[b],y)],True,ret,solid=not ret);f.text((xs[a]+xs[b])/2,y-8,s,12)
msg(0,1,83,'Новая задача');msg(1,2,125,'POST /api/tasks');msg(2,3,167,'INSERT task');msg(3,2,205,'id',True);msg(2,1,243,'JSON: состояние доски',True);msg(1,0,275,'Карточка в бэклоге',True);msg(0,1,317,'Перевод в работу');msg(1,2,357,'POST /api/move');msg(2,3,397,'SELECT WIP; UPDATE');msg(3,2,435,'Результат',True);msg(2,1,467,'JSON / ошибка 400',True);msg(1,0,496,'Обновление / сообщение',True);f.save('07_sequence')
# activity
f=Fig(720,525);f.circ(360,20,9,'#222');f.box(245,48,230,44,'Выбрать задачи спринта',12);f.box(245,119,230,44,'Выбрать карточку «К выполнению»',12,size=13);f.diamond(360,208,65,52);f.text(410,204,'WIP < 3?',14,'start');f.box(245,257,230,44,'Перевести в работу',12);f.box(245,329,230,44,'Выполнить задачу',12);f.box(245,401,230,44,'Перевести в «Готово»',12);f.circ(360,493,13);f.circ(360,493,8,'#222');f.box(12,184,164,48,'Освободить место\nв работе',12,size=13)
for a,b in [(29,48),(92,119),(163,182),(234,257),(301,329),(373,401),(445,480)]:f.line([(360,a),(360,b)],True,solid=True)
f.line([(327.5,208),(176,208)],True,solid=True);f.line([(94,184),(94,141),(245,141)],True,solid=True);f.text(377,246,'[да]',12,'start');f.text(238,198,'[нет]',12);f.save('08_activity')
# deployment
f=Fig(850,320);f.rect(15,15,820,290);f.text(35,42,'«device» Персональный компьютер',18,'start',True);f.rect(38,64,285,172,fill='#f4f4f4');f.text(180,88,'«executionEnvironment»',13);f.text(180,109,'Веб-браузер',17,bold=True);f.box(60,145,240,60,'«artifact»\nindex.html / ui.js / style.css',size=13);f.rect(478,64,332,172,fill='#f4f4f4');f.text(644,88,'«executionEnvironment» Python',13);f.box(495,113,298,48,'«artifact» app.py / schema.sql',size=14);f.box(495,177,298,42,'«artifact» planner.sqlite3',size=14);f.line([(323,140),(478,140)]);f.text(400,127,'HTTP / JSON',13);f.text(400,158,'127.0.0.1:8765',12);f.text(425,275,'Файловая система ОС · отдельный сервер БД не требуется',14);f.save('09_deployment')
# Interface wireframe; matches actual controls; sample task titles.
f=Fig(960,680);f.rect(5,5,950,670,r=6);f.rect(5,5,950,55,r=6,fill='#eeeeee');f.text(24,39,'Agile-планировщик',23,'start',True);f.box(805,17,133,32,'Экспорт CSV',4,size=13)
for x,w,t in [(22,390,'Текущий спринт\nУчебная неделя · 07–13.12.2026'),(425,250,'Выполнено\n1 из 3'),(688,250,'В работе\n1 из 3')]:f.box(x,77,w,75,t,5,size=16)
f.rect(22,169,450,203,6);f.text(38,194,'Новая задача',17,'start',True);f.text(38,219,'Название',12,'start');f.box(38,226,418,28,'Что нужно сделать?',4,size=12);f.text(38,273,'Описание',12,'start');f.rect(38,280,418,29,4);f.box(38,317,130,28,'Приоритет: обычный',4,size=10);f.box(178,317,130,28,'Срок: дд.мм.гггг',4,size=10);f.box(318,317,138,28,'Минуты: 30',4,size=12);f.text(38,361,'[ Добавить в бэклог ]',12,'start')
f.rect(487,169,451,203,6);f.text(503,194,'Завершение спринта',17,'start',True);f.text(503,220,'Ретроспектива',12,'start');f.box(503,229,419,80,'Что получилось и что изменить?',4,size=13);f.box(503,321,150,30,'Закрыть спринт',4,size=12);f.text(22,398,'Доска задач',18,'start',True)
cols=[('Бэклог · 2','Подготовить план\nВысокий · 45 мин','К выполнению'),('К выполнению · 1','Подобрать литературу\nОбычный · 60 мин','В работе'),('В работе · 1','Диаграмма классов\nВысокий · 90 мин','Готово'),('Готово · 1','Разобрать требования\nОбычный · 30 мин','В работе')]
for i,(head,card,act) in enumerate(cols):
 x=22+i*232;f.rect(x,410,220,187,5,fill='#eeeeee');f.text(x+12,435,head,13,'start',True);f.box(x+10,448,200,70,card,4,size=13);f.box(x+10,527,125,28,act,4,size=12)
f.box(32,561,200,29,'Проверить оформление',4,size=11);f.text(22,628,'История спринтов',18,'start',True);f.text(22,652,'Завершенных спринтов пока нет.',13,'start');f.save('10_interface')
