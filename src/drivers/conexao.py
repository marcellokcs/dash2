from selenium import webdriver
from selenium.webdriver.edge.service import Service as EdgeService
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.edge.options import Options as EdgeOptions
from selenium.webdriver.chrome.options import Options as ChromeOptions
import undetected_chromedriver as uc


def get_driver(browser="edge", headless=True, stealth=False):
    """
    Inicializa e retorna um driver configurado.
    
    Parâmetros:
        browser (str): "edge" | "chrome"
        headless (bool): se deve rodar sem abrir a janela
        stealth (bool): se deve usar undetected_chromedriver (apenas para Chrome)
    """
    if browser == "chrome" and stealth:
        options = uc.ChromeOptions()
        if headless:
            options.add_argument("--headless=new")
        #else:
        #    options.add_argument("--start-maximized")
        options.add_argument("--disable-gpu")
        options.add_argument("--window-size=1920,1080")
        driver = uc.Chrome(
            options=options,
            use_subprocess=True,
            driver_executable_path=r"src/drivers/chromedriver.exe"
        )
        return driver

    elif browser == "chrome":
        options = ChromeOptions()
        if headless:
            options.add_argument("--headless=new")
        #else:
        #    options.add_argument("--start-maximized")
        options.add_argument("--disable-gpu")
        options.add_argument("--window-size=1920,1080")
        service = ChromeService(r"src/drivers/chromedriver.exe")
        driver = webdriver.Chrome(service=service, options=options)
        return driver

    elif browser == "edge":
        options = EdgeOptions()
        if headless:
            options.add_argument("--headless=new")
        #else:
        #    options.add_argument("--start-maximized")
        options.add_argument("--disable-gpu")
        options.add_argument("--window-size=1920,1080")
        service = EdgeService(r"src/drivers/msedgedriver.exe")
        driver = webdriver.Edge(service=service, options=options)
        return driver

    else:
        raise ValueError("Parâmetro 'browser' deve ser 'edge' ou 'chrome'")
