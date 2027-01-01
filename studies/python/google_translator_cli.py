from deep_translator import GoogleTranslator

trans = GoogleTranslator(source='auto', target='pt')
t = trans.translate('hello how can i help you?')
print(f'source: {t.src if hasattr(t, "src") else "auto"}')
print(f'destination: {t.dest if hasattr(t, "dest") else "pt"}')
print(f'hello how can i help you? -> {t}')
