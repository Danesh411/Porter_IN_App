from seleniumbase import Driver


def interceptor(request, response):
    print(request , response)

driver = Driver(browser="chrome", wire=True, headless=False)
url = 'https://porter.in/trucks/ahmedabad'
target_request_url_pattern = 'https://porter.in/fare_estimate_v4'

driver.response_interceptor = interceptor
driver.get(url)