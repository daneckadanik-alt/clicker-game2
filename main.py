import json
import os
import random
from kivy.app import App
from kivy.lang import Builder
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.properties import NumericProperty, ListProperty, StringProperty, BooleanProperty
from kivy.clock import Clock
from kivy.animation import Animation
from kivy.core.window import Window
from kivy.utils import get_color_from_hex

# ---------------------------------------------------------------------------
# Python Logic: Кастомные виджеты
# ---------------------------------------------------------------------------

class DiamondButton(Button):
    """
    Кнопка в форме бриллианта, нарисованная через Canvas.
    """
    diamond_color = ListProperty(get_color_from_hex('#89dceb'))
    diamond_border = ListProperty(get_color_from_hex('#74c7ec'))

class ShopItem(BoxLayout):
    """
    Универсальная карточка товара.
    Мы регистрируем кастомное событие 'on_buy', чтобы Kivy понимал его в KV файле.
    """
    title = StringProperty("Название")
    desc = StringProperty("Описание")
    price = NumericProperty(0)
    can_buy = BooleanProperty(False)
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Регистрируем событие, чтобы можно было писать on_buy: ... в KV
        self.register_event_type('on_buy')

    def on_buy(self):
        """Эта функция вызывается при срабатывании события."""
        pass

# ---------------------------------------------------------------------------
# KV-разметка
# ---------------------------------------------------------------------------
KV_DESIGN = """
#:import utils kivy.utils

#:set color_bg utils.get_color_from_hex('#1e1e2e')
#:set color_panel utils.get_color_from_hex('#313244')
#:set color_text utils.get_color_from_hex('#cdd6f4')
#:set color_green utils.get_color_from_hex('#a6e3a1')
#:set color_red utils.get_color_from_hex('#f38ba8')
#:set color_blue utils.get_color_from_hex('#89b4fa')

<DiamondButton>:
    background_color: (0,0,0,0)
    background_normal: ''
    size_hint: None, None
    size: 200, 200
    canvas.before:
        Color:
            rgba: self.diamond_color
        Triangle:
            points: [self.x, self.y + self.height*0.6, self.x + self.width, self.y + self.height*0.6, self.x + self.width*0.8, self.y + self.height]
        Triangle:
            points: [self.x, self.y + self.height*0.6, self.x + self.width*0.2, self.y + self.height, self.x + self.width*0.8, self.y + self.height]
        Color:
            rgba: self.diamond_border
        Triangle:
            points: [self.x, self.y + self.height*0.6, self.x + self.width, self.y + self.height*0.6, self.x + self.width/2, self.y]

    Label:
        text: "CLICK"
        center_x: root.center_x
        center_y: root.center_y + 10
        font_size: '20sp'
        bold: True
        color: (1,1,1,0.5)

<ShopItem>:
    orientation: 'vertical'
    size_hint_y: None
    height: 140
    padding: 10
    spacing: 5
    canvas.before:
        Color:
            rgba: (1, 1, 1, 0.05)
        RoundedRectangle:
            pos: self.pos
            size: self.size
            radius: [10]

    BoxLayout:
        size_hint_y: 0.6
        orientation: 'vertical'
        Label:
            text: root.title
            font_size: '18sp'
            bold: True
            color: color_blue
            text_size: self.size
            halign: 'left'
            valign: 'middle'
        Label:
            text: root.desc
            font_size: '14sp'
            color: color_text
            text_size: self.size
            halign: 'left'
            valign: 'top'

    Button:
        text: f"Купить за ${int(root.price)}"
        size_hint_y: 0.4
        background_normal: ''
        background_color: color_green if root.can_buy else color_red
        color: utils.get_color_from_hex('#11111b')
        bold: True
        # ВАЖНО: Когда нажимаем внутреннюю кнопку, мы "диспатчим" (запускаем)
        # наше кастомное событие on_buy на корневом виджете ShopItem
        on_release: root.dispatch('on_buy')

<GameScreen>:
    canvas.before:
        Color:
            rgba: color_bg
        Rectangle:
            pos: self.pos
            size: self.size

    BoxLayout:
        orientation: 'vertical'
        padding: 20
        spacing: 10

        # --- ВЕРХНЯЯ ПАНЕЛЬ СТАТИСТИКИ ---
        BoxLayout:
            size_hint_y: 0.25
            orientation: 'vertical'
            canvas.before:
                Color:
                    rgba: color_panel
                RoundedRectangle:
                    pos: self.pos
                    size: self.size
                    radius: [0, 0, 20, 20]
            
            Label:
                text: f"${int(app.money)}"
                font_size: '48sp'
                bold: True
                color: color_green
            
            GridLayout:
                cols: 2
                Label:
                    text: f"Сила клика: {int(app.click_power)}"
                    color: color_text
                Label:
                    text: f"Крит. шанс: {int(app.crit_chance)}%"
                    color: color_text
                Label:
                    text: f"Доход: {int(app.auto_income)}/сек"
                    color: color_text
                Label:
                    text: f"Множитель: x{round(app.income_multiplier, 1)}"
                    color: color_text

        # --- ЦЕНТР С БРИЛЛИАНТОМ ---
        AnchorLayout:
            size_hint_y: 0.6
            DiamondButton:
                id: diamond
                on_release: root.on_main_click()

        # --- КНОПКА МАГАЗИНА ---
        AnchorLayout:
            size_hint_y: 0.15
            Button:
                text: "МАГАЗИН УЛУЧШЕНИЙ"
                size_hint: 0.9, 0.7
                background_normal: ''
                background_color: color_blue
                color: utils.get_color_from_hex('#11111b')
                font_size: '18sp'
                bold: True
                on_release: app.root.current = 'shop'

<ShopScreen>:
    canvas.before:
        Color:
            rgba: color_bg
        Rectangle:
            pos: self.pos
            size: self.size

    BoxLayout:
        orientation: 'vertical'
        
        Label:
            text: "МАГАЗИН"
            size_hint_y: 0.1
            font_size: '24sp'
            bold: True
            color: color_text

        ScrollView:
            size_hint_y: 0.8
            bar_width: 10
            bar_color: color_blue
            
            GridLayout:
                cols: 1
                size_hint_y: None
                height: self.minimum_height
                padding: 20
                spacing: 20

                # ИСПОЛЬЗУЕМ on_buy ВМЕСТО on_release
                ShopItem:
                    title: "Заточка граней"
                    desc: "+1 к силе клика."
                    price: app.cost_click
                    can_buy: app.money >= app.cost_click
                    on_buy: app.buy_upgrade('click')

                ShopItem:
                    title: "Авто-майнер"
                    desc: "+2$ в секунду (пассивно)."
                    price: app.cost_auto
                    can_buy: app.money >= app.cost_auto
                    on_buy: app.buy_upgrade('auto')

                ShopItem:
                    title: "Удача"
                    desc: "+5% шанс двойного дохода за клик."
                    price: app.cost_crit
                    can_buy: app.money >= app.cost_crit
                    on_buy: app.buy_upgrade('crit')

                ShopItem:
                    title: "Инвестиции"
                    desc: "+10% ко всему пассивному доходу."
                    price: app.cost_mult
                    can_buy: app.money >= app.cost_mult
                    on_buy: app.buy_upgrade('mult')

        Button:
            text: "ВЕРНУТЬСЯ К ДОБЫЧЕ"
            size_hint_y: 0.1
            background_normal: ''
            background_color: color_panel
            color: color_text
            on_release: app.root.current = 'game'
"""

class GameScreen(Screen):
    """Экран с бриллиантом."""
    def on_main_click(self):
        app = App.get_running_app()
        
        # Расчет заработка
        income = app.click_power
        if random.randint(1, 100) <= app.crit_chance:
            income *= 2
        
        app.money += income
        
        # Анимация
        diamond = self.ids.diamond
        anim = Animation(size=(180, 180), duration=0.05) + Animation(size=(200, 200), duration=0.05)
        anim.start(diamond)

class ShopScreen(Screen):
    pass

class ClickerApp(App):
    # Основные переменные
    money = NumericProperty(0)
    click_power = NumericProperty(1)
    auto_income = NumericProperty(0)
    crit_chance = NumericProperty(0)
    income_multiplier = NumericProperty(1.0)
    
    # Цены
    cost_click = NumericProperty(10)
    cost_auto = NumericProperty(50)
    cost_crit = NumericProperty(200)
    cost_mult = NumericProperty(500)
    
    SAVE_FILE = 'save_diamond.json'

    def build(self):
        Builder.load_string(KV_DESIGN)
        sm = ScreenManager()
        sm.add_widget(GameScreen(name='game'))
        sm.add_widget(ShopScreen(name='shop'))
        Clock.schedule_interval(self.passive_income_tick, 1.0)
        self.load_game()
        return sm

    def passive_income_tick(self, dt):
        if self.auto_income > 0:
            earnings = self.auto_income * self.income_multiplier
            self.money += earnings

    def buy_upgrade(self, upgrade_type):
        if upgrade_type == 'click':
            if self.money >= self.cost_click:
                self.money -= self.cost_click
                self.click_power += 1
                self.cost_click = int(self.cost_click * 1.5)

        elif upgrade_type == 'auto':
            if self.money >= self.cost_auto:
                self.money -= self.cost_auto
                self.auto_income += 2
                self.cost_auto = int(self.cost_auto * 1.4)

        elif upgrade_type == 'crit':
            if self.money >= self.cost_crit and self.crit_chance < 100:
                self.money -= self.cost_crit
                self.crit_chance += 5
                self.cost_crit = int(self.cost_crit * 1.8)

        elif upgrade_type == 'mult':
            if self.money >= self.cost_mult:
                self.money -= self.cost_mult
                self.income_multiplier += 0.1
                self.cost_mult = int(self.cost_mult * 2.0)

        self.save_game()

    def on_stop(self):
        self.save_game()

    def save_game(self):
        data = {
            'money': self.money,
            'click_power': self.click_power,
            'auto_income': self.auto_income,
            'crit_chance': self.crit_chance,
            'income_multiplier': self.income_multiplier,
            'costs': {
                'click': self.cost_click,
                'auto': self.cost_auto,
                'crit': self.cost_crit,
                'mult': self.cost_mult
            }
        }
        try:
            with open(self.SAVE_FILE, 'w') as f:
                json.dump(data, f)
        except Exception as e:
            print(f"Save error: {e}")

    def load_game(self):
        if not os.path.exists(self.SAVE_FILE):
            return
        try:
            with open(self.SAVE_FILE, 'r') as f:
                data = json.load(f)
            self.money = data.get('money', 0)
            self.click_power = data.get('click_power', 1)
            self.auto_income = data.get('auto_income', 0)
            self.crit_chance = data.get('crit_chance', 0)
            self.income_multiplier = data.get('income_multiplier', 1.0)
            costs = data.get('costs', {})
            self.cost_click = costs.get('click', 10)
            self.cost_auto = costs.get('auto', 50)
            self.cost_crit = costs.get('crit', 200)
            self.cost_mult = costs.get('mult', 500)
        except Exception as e:
            print(f"Load error: {e}")

if __name__ == '__main__':
    ClickerApp().run()