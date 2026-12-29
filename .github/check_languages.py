from playwright.sync_api import sync_playwright

root = 'http://127.0.0.1:8000/'
pages = ['', 'controller.html', 'stm8.html', 'optical.html', 'socketcan.html', 'risc.html']

with sync_playwright() as pw:
    browser = pw.chromium.launch(channel='chrome')
    for width in [1280, 390, 320]:
        page = browser.new_page(viewport={'width': width, 'height': 850})
        page.set_default_timeout(4000)
        errors = []
        page.on('pageerror', lambda error: errors.append(str(error)))
        def check(lang):
            assert page.locator('html').get_attribute('lang') == lang
            for key in ['en', 'de']:
                button = page.locator(f'[data-language="{key}"]')
                assert button.is_visible()
                assert button.get_attribute('aria-pressed') == str(key == lang).lower()
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), (width,page.url,lang)
        def switch(lang):
            url = page.url
            page.locator(f'[data-language="{lang}"]').click()
            assert page.url == url
            check(lang)
        for path in pages:
            page.goto(root + 'de/' + path)
            page.wait_for_url(root + path)
            check('de')
            title = page.title()
            switch('en')
            assert page.title() != title
            switch('de')
            assert page.title() == title
            print(width, path, title)
        page.goto(root)
        check('de')
        page.locator('#seek').fill('51')
        assert '8,73' in page.inner_text('#gap')
        switch('en')
        assert '8.73' in page.inner_text('#gap')
        page.click('#play')
        switch('de')
        assert page.get_attribute('#play','aria-label') == 'Simulation anhalten'
        page.click('#play')
        page.click('#jump')
        assert page.inner_text('#time') == '7,4 s'
        page.click('a[href="controller.html"]')
        check('de')
        switch('en')
        page.click('a[href="index.html#work"]')
        check('en')
        switch('de')
        assert not errors, errors
        page.close()
    browser.close()
