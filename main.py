# Voice Assistant
import pyttsx3
import speech_recognition as sr
import colorama
from fuzzywuzzy import fuzz
import datetime
from os import system
import sys
from random import choice
from pyowm import OWM
from pyowm.utils.config import get_default_config
import webbrowser
import configparser
from psutil import virtual_memory as memory
import nltk
import json
import wikipedia as wiki
import re
import requests
from bs4 import BeautifulSoup
from forex_python.converter import CurrencyRates
from PyQt5 import QtWidgets, QtCore
import interface
import threading
import os
from dotenv import load_dotenv

load_dotenv()

with open('intents.json', 'r', encoding="UTF-8") as f:
    BOT_CONFIG = json.load(f)


class Assistant(QtWidgets.QMainWindow, interface.Ui_MainWindow, threading.Thread):
    settings = configparser.ConfigParser()
    settings.read('settings.ini')

    config_dict = get_default_config()
    config_dict['language'] = 'ru'

    def __init__(self):
        super().__init__()
        self.setupUi(self)
        self.pushButton.clicked.connect(self.start_thread)
        self.pushButton_2.clicked.connect(self.stop)
        self.working = False

        self.engine = pyttsx3.init()
        self.r = sr.Recognizer()
        self.text = ''

        self.cmds = {
            ('текущее время', 'сейчас времени', 'который час'): self.time,
            ('привет', 'добрый день', 'здравствуй'): self.hello,
            ('пока', 'вырубись'): self.quite,
            ('выключи компьютер', 'выруби компьютер'): self.shut,
            ('какая погода', 'погода', 'погода на улице'): self.weather,
            ('добавить задачу', 'добавить заметку', 'создай заметку', 'создай задачу'): self.task_planner,
            ('список задач', 'список заметок', 'задачи', 'заметки'): self.task_list,
            ('загруженость компьютера', 'загруженость системы', 'загруженость',
             'состояние системы', 'какая загрузка системы', 'какая загрузка'): self.check_memory,
            ('включи музыку', 'вруби музон', 'вруби музыку', 'включи музон', 'врубай музыку'): self.music,
            ('расскажи анекдот', 'анекдот', 'пошути'): self.joke,
            ('какой курс валют', 'скажи курс валют', 'курс валют'): self.currency,
            ("поставь лучшего исполнителя в мире", "поставь любимого", "включи любимого"): self.kencarson,
            ("Расскажи об истории Казахстана", "расскажи интересный факт о Казахстане", "Интересные факты о Казахстане", "Факты о Казахстане",'расскажи интересный факт из истории казахстана', "расскажи что-нибудь интересное из истории казахстана", "расскажи удивительный факт из истории казахстана"): self.history,
            ('Хочу пойти в театр в Алматы', "Купить билеты в театр", "Хочу купить билеты в театр в Алматы"): self.theatre,
            ('Хочу пойти в кино в Алматы', "Купить билеты в кино", "Хочу купить билеты в кино в Алматы", "Хочу посмотреть кино в Алматы", "Хочу пойти в кино", "Кино в Алматы"): self.kino,
            ("Хочу пойти на концерт", "Хочу купить билеты на концерт в Алматы", "Концерты в Алматы", "Пойти на концерт в Алматы", "Купить билеты на концерт в Алматы", "купить билеты на концерт"): self.concerts,
            ("Расскажи о последних новостях в Казахстане", "Последние новости Казахстана", "Последние новости страны", "Новости Казахстана", "Новости страны", "Расскажи о последних новостях страны", "расскажи последние новости", "расскажи новости Казахстана", "новости казахстан"): self.kznews,
            ("Традиции казахского народа", "древние традиции казахского", "какие были древние традиции у казахов", "какие традиции были у казахов", "традиии казахов", "традиии казахского народа", "какие традиции есть у казахов", "какие традиции есть в Казахстане", "традиции в Казахстане"): self.traditions,
            ("Молодые артисты из Казахтана", "Талантливые певцы из Казахстана", "каких молодых артистов слушают в Казахстане", "кого слушают в казахстане", "каких певцов из Казахстана сейчас слушают"): self.artists,
            ("поставь песни золото", "поставь песни золота", "включи золото", "включи песни золота"): self.zoloto,
            ("поставь песни лили", "поставь песни лили", "включи лили", "включи песни лили"): self.liili,
            ("поставь песни скриптонита", "поставь скриптонита", "включи скриптонита", "включи песни скриптонита"): self.skrip,
        }

        self.ndels = ['аяна', 'аяночка', 'аян', 'ладно', 'не могла бы ты', 'пожалуйста',
                      'текущее', 'сейчас']

        self.commands = [
            'текущее время', 'сейчас времени', 'который час',
            'открой браузер', 'открой интернет', 'запусти браузер',
            'привет', 'добрый день', 'здравствуй',
            'пока', 'вырубись',
            'выключи компьютер', 'выруби компьютер',
            'какая погода', 'погода', 'погода на улице', 'какая погода на улице',
            'добавить задачу', 'добавить заметку', 'создай заметку', 'создай задачу'
                                                                     'список задач', 'список заметок', 'задачи',
            'заметки',
            'загруженость компьютера', 'загруженость системы', 'какая загрузка',
            'включи музыку', 'вруби музон', 'вруби музыку', 'включи музон', 'врубай музыку',
            'расскажи анекдот', 'анекдот', 'пошути',
        ]

        self.num_task = 0
        self.j = 0
        self.ans = ''

        wiki.set_lang('ru')

    def cleaner(self, text):
        self.text = text

        for i in self.ndels:
            self.text = self.text.replace(i, '').strip()
            self.text = self.text.replace('  ', ' ').strip()

        self.ans = self.text

        for i in range(len(self.commands)):
            k = fuzz.ratio(text, self.commands[i])
            if (k > 70) & (k > self.j):
                self.ans = self.commands[i]
                self.j = k

        return str(self.ans)

    def check_memory(self):
        mem = memory()
        self.talk(f'Компьютер загружен на {round(mem.percent)}%')

    def intent_cleaner(self, text):
        cleaned_text = ''
        for i in text.lower():
            if i in 'абвгдеёжзийклмнопрстуфхцчшщъыьэюяabcdefghijklmnopqrstuvwxyz ':
                cleaned_text += i
        return cleaned_text

    def match(self, text, example):
        return nltk.edit_distance(text, example) / len(example) < 0.4 if len(example) > 0 else False

    def get_intent(self, text):
        for intent in BOT_CONFIG['intents']:
            if 'examples' in BOT_CONFIG['intents'][intent]:
                for example in BOT_CONFIG['intents'][intent]['examples']:
                    if self.match(self.intent_cleaner(text), self.intent_cleaner(example)):
                        return intent

    def intenter(self, text):
        intent = self.get_intent(text)

        if intent is None:
            return

        self.talk(choice(BOT_CONFIG['intents'][intent]['responses']))

    def task_planner(self):
        self.talk("Что добавить в список задач?")
        task = self.listen()

        with open('TODO_LIST.txt', 'a') as file:
            file.write(f'{task}\n')

        self.talk(f'Задача {task} добавлена в список задач!')

    def task_list(self):
        with open('TODO_LIST.txt', 'r') as file:
            tasks = file.read()
        self.talk(f"Список задач:\n{tasks}")

    def wiki_search(self, task):
        try:
            info = wiki.summary(task, sentences=3)
            self.talk((info.replace('англ', '')).replace('род.', 'родился').replace('(.', '').replace(')', '')
                      .replace(';', '').replace("(урожд. —", "").replace("урожд.", "").replace("  ", " "))
        except wiki.exceptions.PageError:
            pass
        except wiki.exceptions.WikipediaException:
            pass

    def music(self):
        self.talk(choice(['Приятного прослушивания!', 'Наслаждайтесь!', 'Прия   тного прослушивания музыки']))
        music_list = ['https://www.youtube.com/watch?v=IjwBMrxlOOA', 'https://www.youtube.com/watch?v=qj3-riPaHx8',
                      'https://www.youtube.com/watch?v=8-_4pilz70c', 'https://www.youtube.com/watch?v=ebfboqfPYGk']
        webbrowser.open(choice(music_list))

    def kencarson(self):
        self.talk(choice(['Кен Карсон летссссссс гоooooooуууууууу еееееееее', "Кен Карсон лучший"]))
        ken_list = ['https://youtu.be/LcjkHLlcTi4', 'https://youtu.be/XDocuspdgVk',
                      'https://youtu.be/ppUGaXd9pzY', 'https://youtu.be/yxP4pvEQVos']
        webbrowser.open(choice(ken_list))

    def history(self):
        self.talk(choice(['Казахстан — родина тюльпанов и яблок.','Лошади впервыебыли одомашнены на территории современного Казахстана.', 'Каждая третья пуля советских войск в Великой Отечественной войне была выплавлена из казахстанского свинца.', "Казахстан был местом запуска первого человека в космос, Юрия Гагарина, в 1961 году. Космодром Байконур в Казахстане остается одним из крупнейших и наиболее активных космодромов в мире.", "Территория Казахстана играла ключевую роль в исторической торговой сети Великой шелковой дороги. Этот маршрут был важным путем для обмена товарами и культурой между Востоком и Западом в течение многих веков."]))

    def theatre(self):
        self.talk(choice(['Хорошего похода в театр!']))
        theatre_list = ['https://sxodim.com/almaty/events/teatr']
        webbrowser.open(choice(theatre_list))

    def kino(self):
        self.talk(choice(['Приятного просмотра!']))
        kino_list = ['https://kino.kz/']
        webbrowser.open(choice(kino_list))

    def concerts(self):
        self.talk(choice(['Хорошо отдохнуть!']))
        concerts_list = ['https://sxodim.com/almaty/events/kontserty']
        webbrowser.open(choice(concerts_list))

    def kznews(self):
        self.talk(choice(['Вот последние новости страны.']))
        kznews_list = ['https://tengrinews.kz/']
        webbrowser.open(choice(kznews_list))

    def traditions(self):
        self.talk(choice(['Той дастархан - особая форма торжества, организуемого к празднику или во время него. Помимо посиделок за столом, во время той дастархан, проводятся спортивные, музыкальные, песенные состязания (айтыс), скачки.', "Тусау кесу - по казахскому обычаю, в день, когда ребенок сделал свои первые шаги, в юрту приглашался самый старый и уважаемый в ауле человек. Он должен был перерезать ножом специальные веревки, опутывающие ножки ребенка (разрезание пут). Делалось это для того, чтобы в будущем малыш мог красиво ходить и быстро бегать.", "Асар - семья, у которой возникла необходимость выполнить какую-либо спешную, подчас тяжелую работу, имеет право позвать в помощники родственников, друзей и соседей. По окончанию дела, для помощников накрывается богатый стол.", "Туган жерге аунату - древняя традиция. Согласно ей, человека, долгое время прожившего вдали от родных мест, по возвращении следовало обвалять в земле", "Бата беру - один из древних обычаев казахского народа, суть которого заключается в благословении от старших по возрасту."]))

    def artists(self):
        self.talk(choice(['Zoloto - молодой и талантливый казахстанский певец, чья музыкальная карьера стремительно развивается. Он известен своим уникальным стилем, сочетающим элементы хип-хопа, R&B и поп-музыки. Его мелодичные песни и глубокие тексты привлекают внимание слушателей, и он становится все более востребованным на музыкальной сцене не только в Казахстане, но и за ее пределами.', 'Liili - талантливая казахстанская певица, обладающая потрясающим голосом и харизмой на сцене. Она прославилась своими эмоциональными и мелодичными песнями, которые часто звучат на радиостанциях и становятся хитами. Liili также известна своей активной деятельностью в социальных сетях, где она поддерживает своих поклонников и делится своими музыкальными достижениями.', 'Скриптонит - один из наиболее известных рэп-исполнителей из Казахстана. Его музыка отличается глубокими текстами и характерным стилем исполнения. Скриптонит приобрел популярность благодаря своим хитам и сотрудничеству с другими известными рэп-артистами. Его работы часто звучат как в Казахстане, так и за его пределами, и он считается одним из влиятельных представителей рэп-сцены в регионе.']))

    def zoloto(self):
        self.talk(choice(['Приятного прослушивания!', 'Наслаждайтесь!', 'Приятного прослушивания музыки']))
        zoloto_list = ['https://music.yandex.kz/artist/2701786']
        webbrowser.open(choice(zoloto_list))

    def liili(self):
        self.talk(choice(['Приятного прослушивания!', 'Наслаждайтесь!', 'Приятного прослушивания музыки']))
        liili_list = ['https://music.yandex.kz/artist/10294988']
        webbrowser.open(choice(liili_list))

    def skrip(self):
        self.talk(choice(['Приятного прослушивания!', 'Наслаждайтесь!', 'Приятного прослушивания музыки']))
        skrip_list = ['https://music.yandex.kz/artist/3246342']
        webbrowser.open(choice(skrip_list))

    def translate(self, task):
        self.talk(choice(['Сейчас попытаюсь перевести', 'Сейчас переведу', 'Сейчас попробую перевести']))
        variants = ['переведи', 'перевести', 'перевод', 'перевести', 'переводить']
        for i in variants:
            print(i)
            task = task.replace(i, '').replace('  ', ' ')
        print(task)
        webbrowser.open(f'https://translate.google.com/#view=home&op=translate&sl=auto&tl=ru&text={task}')

    def search_on_map(self, task):
        for j in ('найди на карте', 'найти на карте', 'поищи на карте'):
            task = task.replace(j, '').replace('  ', ' ').strip()
            for i in ['находится', 'расположен', 'где']:
                for k in ['мне', 'нам', 'всем', 'им']:
                    if fuzz.ratio(task.split()[0], i) > 70 or fuzz.ratio(task.split()[0], k) > 70:
                        task = ' '.join(task.split()[1:])
                    task = task.replace(i, '').replace(k, '').replace('  ', ' ').strip()
        webbrowser.open(f'https://google.com/maps/search/{task}')
        self.talk(choice(['Сейчас всё найду', 'Ищу на карте', 'Уже ищу']))

    def web_search(self, search):
        words = ['найди', 'найти', 'ищи', 'кто такой', 'что такое']
        remove = ["пожалуйста", "ладно", "давай", "сейчас"]
        for i in words:
            search = search.replace(i, '')
            for j in remove:
                search = search.replace(j, '')
                search = search.strip()
        self.talk(f"Ищу {search}")
        webbrowser.open(f'https://www.google.com/search?q={search}&oq={search}'
                        f'81&aqs=chrome..69i57j46i131i433j0l5.2567j0j7&sourceid=chrome&ie=UTF-8')

        self.wiki_search(search)

    def recognizer(self):
        self.text = self.cleaner(self.listen())
        print(self.text)

        if self.text.startswith(('открой', 'запусти', 'зайди', 'зайди на')):
            self.opener(self.text)

        elif self.text.startswith(('найди на карте', 'найти на карте', 'поищи на карте')):
            self.search_on_map(self.text)

        elif self.text.startswith(('найди', 'найти', 'ищи', 'кто такой', 'что такое')):
            self.web_search(self.text)

        elif self.text.startswith(('переведи', 'перевести', 'перевод', 'перевести', 'переводить')):
            self.translate(self.text)

        for tasks in self.cmds:
            for task in tasks:
                if fuzz.ratio(task, self.text) >= 80:
                    self.cmds[tasks]()
                    return

        self.intenter(self.text)

    def currency(self):
        self.talk(f'Курс доллара к евро: {(CurrencyRates().get_rate("USD", "EUR")):2f}')

    def joke(self):
        link = requests.get('http://anekdotme.ru/random')
        parse = BeautifulSoup(link.text, "html.parser")
        select = parse.select('.anekdot_text')
        get = (select[0].getText().strip())
        reg = re.compile('[^a-zA-Zа-яА-я ^0-1-2-3-4-5-6-7-8-9:.,!?-]')
        joke = reg.sub('', get)
        self.talk(joke)

    def time(self):
        now = datetime.datetime.now()
        self.talk(f"Сейчас {now.hour} : {now.minute}")

    def opener(self, task):
        links = {
            ('youtube', 'ютуб', 'ютюб'): 'https://youtube.com/',
            ('вк', 'вконтакте', 'контакт', 'vk'): 'https:vk.com/feed',
            ('браузер', 'интернет', 'browser'): 'https://google.com/',
            ('insta', 'instagram', 'инста', 'инсту'): 'https://www.instagram.com/',
            ('почта', 'почту', 'gmail', 'гмейл', 'гмеил', 'гмаил'): 'http://gmail.com/',
        }
        j = 0
        if 'и' in task:
            task = task.replace('и', '').replace('  ', ' ')
        double_task = task.split()
        if j != len(double_task):
            for i in range(len(double_task)):
                for vals in links:
                    for word in vals:
                        if fuzz.ratio(word, double_task[i]) > 75:
                            webbrowser.open(links[vals])
                            self.talk('Открываю ' + double_task[i])
                            j += 1
                            break

    def cfile(self):
        try:
            cfr = Assistant.settings['SETTINGS']['fr']
            if cfr != 1:
                file = open('settings.ini', 'w', encoding='UTF-8')
                file.write('[SETTINGS]\ncountry = KZ\nplace = Almaty\nfr = 1')
                file.close()
        except Exception as e:
            print('Перезапустите Ассистента!', e)
            file = open('settings.ini', 'w', encoding='UTF-8')
            file.write('[SETTINGS]\ncountry = KZ\nplace = Almaty\nfr = 1')
            file.close()

    def quite(self):
        self.talk(choice(['Надеюсь мы скоро увидимся', 'Рада была помочь', 'Пока пока', 'Я отключаюсь']))
        self.engine.stop()
        system('cls')
        sys.exit(0)

    def shut(self):
        self.talk("Подтвердите действие!")
        text = self.listen()
        print(text)
        if (fuzz.ratio(text, 'подтвердить') > 60) or (fuzz.ratio(text, "подтверждаю") > 60):
            self.talk('Действие подтверждено')
            self.talk('До скорых встреч!')
            system('shutdown /s /f /t 10')
            self.quite()
        elif fuzz.ratio(text, 'отмена') > 60:
            self.talk("Действие не подтверждено")
        else:
            self.talk("Действие не подтверждено")

    def hello(self):
        self.talk(choice(['Сәлем', 'Привет', "Здравствуйте"]))

    def weather(self):
        place = Assistant.settings['SETTINGS']['place']
        country = Assistant.settings['SETTINGS']['country']
        country_and_place = place + ", " + country
        owm = OWM(os.getenv("OWM_API_KEY"))
        mgr = owm.weather_manager()
        observation = mgr.weather_at_place(country_and_place)

        w = observation.weather

        status = w.detailed_status
        w.wind()
        humidity = w.humidity
        temp = w.temperature('celsius')[
            'temp']
        self.talk("В городе " + str(place) + " сейчас " + str(status) +
                  "\nТемпература " + str(
            round(temp)) + " градусов по цельсию" +
                  "\nВлажность составляет " + str(humidity) + "%" +
                  "\nСкорость ветра " + str(w.wind()['speed']) + " метров в секунду")

    def talk(self, text):
        self.engine = pyttsx3.init(debug=True)
        print(text)
        item = QtWidgets.QListWidgetItem()
        item.setTextAlignment(QtCore.Qt.AlignLeft)

        item.setText('АЯНА:'+ "\n" + text)
        self.listWidget.addItem(item)
        self.listWidget.scrollToBottom()

        self.engine.say(text)
        self.engine.runAndWait()
        self.engine.stop()

    def listen(self):
        self.text = ''

        with sr.Microphone() as source:
            print(f"{colorama.Fore.LIGHTGREEN_EX}Я вас слушаю...")
            self.r.adjust_for_ambient_noise(source)
            audio = self.r.listen(source)
            try:
                self.text = self.r.recognize_google(audio, language="ru-RU").lower()
            except Exception as e:
                print(e)

            if self.text != '':
                item = QtWidgets.QListWidgetItem()
                item.setTextAlignment(QtCore.Qt.AlignRight)
                item.setText('ВЫ:' + '\n' + self.text)
                self.listWidget.addItem(item)
                self.listWidget.scrollToBottom()

            return self.text

    def start_thread(self):
        self.cfile()
        self.hello()
        self.working = True
        self.thread = threading.Thread(target=self.main)
        self.thread.start()

    def stop(self):
        self.working = False
        self.quite()

    def main(self):

        while self.working:
            try:
                self.recognizer()
            except Exception as ex:
                print(ex)


if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    window = Assistant()
    window.show()
    sys.exit(app.exec_())