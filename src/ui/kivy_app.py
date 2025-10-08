from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.core.clipboard import Clipboard
from core.generator import PasswordGenerator

class PasswordGeneratorApp(App):
    def build(self):
        self.title = "Password Generator"
        layout = BoxLayout(orientation='vertical', padding=10, spacing=10)

        self.password_label = Label(text="Generated Password:")
        layout.add_widget(self.password_label)

        self.password_input = TextInput(readonly=True, multiline=False)
        layout.add_widget(self.password_input)

        generate_button = Button(text="Generate Password")
        generate_button.bind(on_press=self.generate_password)
        layout.add_widget(generate_button)

        copy_button = Button(text="Copy to Clipboard")
        copy_button.bind(on_press=self.copy_to_clipboard)
        layout.add_widget(copy_button)

        return layout

    def generate_password(self, instance):
        generator = PasswordGenerator()
        password = generator.generate_password(20)
        self.password_input.text = password
        self.password_label.text = "Generated Password:"

    def copy_to_clipboard(self, instance):
        Clipboard.copy(self.password_input.text)

if __name__ == '__main__':
    PasswordGeneratorApp().run()