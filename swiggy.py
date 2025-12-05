from curl_cffi import requests
import requests as r_requests
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
import json
from urllib.parse import quote
from parsel import Selector
import re
# import blackboxprotobuf

# from amazon_s3 import prepare_upload
# from configs import get_random_proxy
HEADERS = {
    'accept': '*/*',
    'accept-language': 'en-US,en;q=0.9',
    'content-type': 'application/json',
    'matcher': '8887c8ecbcc77dag9dfceca',
    'origin': 'https://www.swiggy.com',
    'priority': 'u=1, i',
    'referer': 'https://www.swiggy.com/instamart/search?custom_back=true',
    'sec-ch-ua': '"Not)A;Brand";v="8", "Chromium";v="138", "Google Chrome";v="138"',
    'sec-ch-ua-mobile': '?0',
    'sec-ch-ua-platform': '"Windows"',
    'sec-fetch-dest': 'empty',
    'sec-fetch-mode': 'cors',
    'sec-fetch-site': 'same-origin',
    'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36',
    'x-build-version': '2.291.0',
}
APP_HEADERS = {
    "Content-Type": "application/json",
    "User-Agent": "Swiggy-Android",
}


def convert_bytes(obj):
    if isinstance(obj, bytes):
        try:
            return obj.decode("utf-8")
        except UnicodeDecodeError:
            return obj.hex()
    elif isinstance(obj, dict):
        return {k: convert_bytes(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [convert_bytes(v) for v in obj]
    return obj


def fetch_rating(product_id, lat, lng):
    import requests
    url = "https://disc.swiggy.com/api/v1/instamart/product"
    params = {
        "lat": str(lat),
        "lng": str(lng),
        "product.product_id": product_id
    }
    headers = {
        "Accept": "application/x-protobuf",
        "accessibility_enabled": "false",
        "app-version": "4.85.0",
        "Content-Type": "application/json; charset=utf-8",
        "deviceId": "b19f07bfaf661f6e",
        "latitude": str(lat),
        "longitude": str(lng),
        "screen-name": "store-item-view-instamart",
        "User-Agent": "Swiggy-Android"
    }

    resp = requests.get(url, headers=headers, params=params)
    resp.raise_for_status()
    msg, typedef = blackboxprotobuf.decode_message(resp.content)
    msg_clean = convert_bytes(msg)
    json_data = json.dumps(msg_clean, ensure_ascii=False)
    # print(json.dumps(msg_clean, ensure_ascii=False))
    match = re.search(r'"27"\s*:\s*\{.*?\}', json_data, re.S)
    if match:
        try:
            json_str = match.group(0).split(':', 1)[1].strip()
            result = json.loads(json_str)
            return {'avg_rating': result['1'], 'sentiment': result['2'], 'rating_count': result['3']}
        except:
            return None
    return None


class SwiggyKeyword:
    def __init__(self, pincode=None, keyword=None, product_id=None, product_url=None, input_address=None):
        self.pincode = pincode
        self.keyword = keyword
        self.product_id = product_id
        self.product_url = product_url
        self.input_address = input_address
        self.request_calls = []

    def pin_to_place(self):
        try:
            if self.input_address:
                url = f"https://www.swiggy.com/dapi/misc/place-autocomplete?input={self.input_address}&types="
            elif self.pincode:
                url = f"https://www.swiggy.com/dapi/misc/place-autocomplete?input={self.pincode}&types="
            else:
                pass
                
            response = requests.get(url=url, headers=HEADERS)
            selector = Selector(response.text)
            address = selector.jmespath('data[0].description').get()
            place_id = selector.jmespath('data[0].place_id').get()
            if address and place_id:
                self.request_calls.append({'request': url, 'method': 'GET', 'name': 'PINCODE_TO_PLACE_ID'})

                return {
                    "status": 200,
                    "pincode": self.pincode,
                    "address": address,
                    "placeId": place_id
                }
            else:
                return {
                    "error": "ERROR_PLACE_NOT_FOUND",
                    "pincode": self.pincode,
                    "address": "",
                    "placeId": ""
                }

        except Exception as e:
            print("pin_to_place", e)
            return {
                "error": "ERROR_FETCHING_PLACE",
                "pincode": self.pincode,
                "address": "",
                "placeId": ""
            }

    def place_id_to_lat_long(self, placeId):
        try:
            if placeId:
                url = f"https://www.swiggy.com/dapi/misc/address-recommend?place_id={placeId}"
                response = requests.get(url=url, headers=HEADERS)
                selector = Selector(response.text)
                self.address = selector.jmespath('data[0].formatted_address').get()
                self.lat = selector.jmespath('data[0].geometry.location.lat').get()
                self.long = selector.jmespath('data[0].geometry.location.lng').get()

                self.request_calls.append({'request': url, 'method': 'GET', 'name': 'PLACE_ID_TO_LAT_LONG'})
                return {
                    "status": 200,
                    "address": self.address,
                    "placeId": placeId,
                    "lat": self.lat,
                    "long": self.long
                }

            else:
                return {
                    "error": "ERROR_PLACE_ID_IS NULL",
                    "address": "",
                    "placeId": placeId,
                    "lat": "",
                    "long": ""
                }

        except Exception as e:
            print("place_id_to_lat_long", e)
            return {
                "error": "ERROR_FETCHING_LAT_LONG",
                "address": "",
                "placeId": "",
                "lat": "",
                "long": ""
            }

    def encode_cookie_value(self, address, lat, long):
        if address and lat and long:
            user_location_str = json.dumps({'address': address, 'lat': lat, 'lng': long})
            user_location_encoded = quote(user_location_str)
            cookies = {'cookies': {
                'userLocation': user_location_encoded,
                '_device_id': 'd947c398-bb67-304e-dc06-40b7d5353ea7',
                'tid': 's%3A8a4b299d-d634-4b7c-a034-df172f6026ae.MPMXIaIGoYrbjlHQDVcjCChhgj5f52cWcJRt9WpsyNk',
            }, 'address': address, 'lat': lat, 'long': long}

            with open('cookie_mappings.json', 'r') as cm:
                cookie_mappings = json.loads(cm.read())

            with open('cookie_mappings.json', 'w') as cm:
                cookie_mappings[self.pincode] = cookies
                cm.write(json.dumps(cookie_mappings))

            return cookies['cookies']
        else:
            return None

    def cookie_exists(self, pincode):
        with open('cookie_mappings.json', 'r') as cm:
            mappings = json.loads(cm.read())
        if pincode in mappings:
            cookies = mappings[pincode]['cookies']
            self.address = mappings[pincode]['address']
            self.lat = mappings[pincode]['lat']
            self.long = mappings[pincode]['long']
            return cookies
        else:
            return None

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=4),
        retry=retry_if_exception_type(requests.RequestsError)
    )
    def _post_request(self, url, headers, params, json_data, proxies):
        # print(cookies)
        response = requests.post(
            url,
            headers=headers,
            params=params,
            # cookies=cookies,
            json=json_data,
            proxies=proxies,
            verify=False
        )

        if response.status_code >= 400:
            response.raise_for_status()

        return response

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=4),
        retry=retry_if_exception_type(requests.RequestsError)
    )
    def _get_request(self, url, headers, cookies):
        proxies = get_random_proxy()
        response = r_requests.get(
            url,
            headers=headers,
            cookies=cookies,
            proxies=proxies,
            verify=False
        )

        if response.status_code >= 400:
            response.raise_for_status()

        return response

    def search_keyword(self, page_number=0, offset=0):
        print(offset)
        params = {
            "lat": f"{self.lat}",
            "lng": f"{self.long}",
            "page_name": "search",
        }
        json_data = {
            "augmentation_context": {
                "operations": [
                    "AUGMENTATION_OPERATION_QUERY_SPELL_CORRECTION",
                ],
            },
            "page_type": "PAGE_TYPE_INSTAMART_AUTO_SUGGEST_PAGE",
            "query": f"{self.keyword}",
            "search_results_offset": int(offset),
        }
        url = f"https://disc.swiggy.com/api/v1/instamart/search"

        try:
            proxies = get_random_proxy()
            self.response = self._post_request(url, APP_HEADERS, params, json_data, proxies)
            self.request_calls.append({'request': url, 'method': 'POST', 'name': 'SEARCH_KEYWORD'})
        except requests.RequestsError as e:
            return {"error": "REQUEST_FAILED", "details": str(e)}

    def search_product(self, cookies):
        if not cookies:
            return {
                "error": "ERROR_FETCHING_PRODUCT_DATA_COOKIE_MISSING"
            }

        # if not store_id:
        #     return {
        #         "error": "ERROR_FETCHING_PRODUCT_DATA_STORE_ID_MISSING"
        #     }

        if self.product_id:
            url = f"https://www.swiggy.com/instamart/item/{self.product_id}"
        elif self.product_url:
            params_split = self.product_url.split('?')
            if len(params_split) > 1:
                url_path_split = params_split[0].split('/')
                if not url_path_split[0]:
                    product_id = url_path_split[-2]
                    url = f"https://www.swiggy.com/instamart/item/{product_id}"
                    self.product_id = product_id
                else:
                    product_id = url_path_split[-1]
                    url = f"https://www.swiggy.com/instamart/item/{product_id}"
                    self.product_id = product_id
            else:
                url_path_split = params_split[0].split('/')
                if not url_path_split[-1]:
                    product_id = url_path_split[-2]
                    url = f"https://www.swiggy.com/instamart/item/{product_id}"
                    self.product_id = product_id
                else:
                    product_id = url_path_split[-1]
                    url = f"https://www.swiggy.com/instamart/item/{product_id}"
                    self.product_id = product_id
        else:
            return {"error": "PRODUCT_ID_OR_PRODUCT_URL_REQUIRED"}

        try:
            self.response = self._get_request(url, headers=HEADERS, cookies=cookies)

            self.request_calls.append({'request': url, 'method': 'GET', 'name': 'SEARCH_PRODUCT'})
        except requests.RequestsError as e:
            return {"error": "REQUEST_FAILED", "details": str(e)}

    def get_store_id(self, cookies):
        url = "https://www.swiggy.com/instamart"
        try:
            self.response = self._get_request(url, headers=HEADERS, cookies=cookies)
        except requests.RequestsError as e:
            return {"error": "REQUEST_FAILED", "details": str(e)}
        try:
            store_ids = re.findall(r'"storeId":"(\d+)"|"podId":"(\d+)"', self.response.text)
            if store_ids:
                self.request_calls.append({'request': url, 'method': 'GET', 'name': 'STORE_ID'})
                if store_ids[0][0]:
                    return store_ids[0][0]
                else:
                    return store_ids[0][-1]

            else:
                return None
        except Exception as e:
            return None

    def parse_listing_page(self):
        try:
            if self.response.status_code == 200:
                s3_url = prepare_upload(html_page=self.response.text, params=self.keyword.replace(' ', '_'))
                selector = Selector(self.response.text)
                communication = selector.jmespath('success.communication').get()
                if not communication:
                    items = []
                    next_offset = selector.jmespath('success.searchResultsOffset').get()
                    for card in selector.jmespath('success.cards').getall():
                        card_selector = Selector(text=json.dumps(card))
                        for listing in card_selector.jmespath('card.card.gridElements.infoWithStyle.items').getall():
                            if not len(listing['variations']) > 1:
                                final = listing['variations'][0]
                                listing.pop('variations')
                                final.update(listing)
                                final['images'] = [
                                    "https://instamart-media-assets.swiggy.com/swiggy/image/upload/fl_lossy,f_auto,q_auto,h_600/" + url
                                    for url in final['imageIds']]
                                items.append(final)

                    result = {
                        'pincode': self.pincode,
                        'address': self.address,
                        'lat': self.lat,
                        'long': self.long,
                        'items': items,
                        'offset': next_offset,
                        'page_save_url': s3_url
                    }

                    return result
                else:
                    if communication.get("swiggyNotPresent", {}).get("swiggyNotPresent"):
                        return {
                            'error': 'ERROR_FETCHING_LISITNG_DATA',
                            'result': ''
                        }
            else:
                return {
                    'error': 'ERROR_FETCHING_LISITNG_DATA',
                    'result': ''
                }
        except Exception as e:
            print(e)
            return {
                "error": "ERROR_PARSING_LISTING_DATA",
                "result": '',
                "details": str(e)
            }

    def parse_product_page(self):
        try:
            if self.response.status_code == 200:
                # selector = Selector(self.response.text)
                # if selector.jmespath('statusCode').get() == 0:
                #     item = selector.jmespath('data.item').get()
                #     if not len(item['variations']) > 1:
                #         final = item['variations'][0]
                #         item.pop('variations')
                #         final.update(item)
                #         final['images'] = ["https://media-assets.swiggy.com/swiggy/image/upload/fl_lossy,f_auto,q_auto,w_252,h_272/" + url for url in final['images']]
                #         final['rating'] = fetch_rating(item['product_id'], self.lat, self.long)
                #         final['store_details'] = selector.jmespath('data.storeDetails').get()
                #         return final
                #     else:
                #         for variation in item["variations"]:
                #             variation['images'] = ["https://media-assets.swiggy.com/swiggy/image/upload/fl_lossy,f_auto,q_auto,w_252,h_272/" + url for url in variation['images']]
                #         item['rating'] = fetch_rating(item['product_id'], self.lat, self.long)
                #         item['store_details'] = selector.jmespath('data.storeDetails').get()
                #         return item

                selector = Selector(text=self.response.text)
                scripts = selector.xpath('//script[@type="text/javascript"]/text()').getall()
                for script in scripts:
                    if 'window.___INITIAL_STATE___' in script:
                        json_str = script.split('window.___INITIAL_STATE___ = ')[1].strip().split('var App')[
                            0].strip().rstrip(';')
                        s3_url = prepare_upload(html_page=self.response.text, params=self.product_id.replace(' ', '_'))
                        # json_data = json.loads(json_str)
                        json_selector = Selector(json_str)
                        item = json_selector.jmespath('productV2.itemData').get()

                        if len(item['variations']) <= 1:
                            final = item['variations'][0]
                            item.pop('variations')
                            final.update(item)
                            final['page_save_url'] = s3_url
                            final['images'] = [
                                "https://instamart-media-assets.swiggy.com/swiggy/image/upload/fl_lossy,f_auto,q_auto,h_600/" + url
                                for url in final['imageIds']]
                            final['rating'] = fetch_rating(item['productId'], self.lat, self.long)
                            final['store_details'] = json_selector.jmespath('storeDetailsV2').get()
                            return final
                        else:
                            item['page_save_url'] = s3_url
                            for variation in item["variations"]:
                                variation['images'] = [
                                    "https://instamart-media-assets.swiggy.com/swiggy/image/upload/fl_lossy,f_auto,q_auto,h_600/" + url
                                    for url in variation['imageIds']]
                            item['rating'] = fetch_rating(item['productId'], self.lat, self.long)
                            item['store_details'] = json_selector.jmespath('storeDetailsV2').get()  # check path
                            return item

                else:
                    print(self.response.status_code, self.response.text)
                    return {
                        'error': 'ERROR_FETCHING_PRODUCT_DATA',
                        'result': ''
                    }
            else:
                print(self.response.status_code, self.response.text)
                return {
                    'error': 'ERROR_FETCHING_PRODUCT_DATA',
                    'result': ''
                }
        except Exception as e:
            print(e)
            return {
                "error": "ERROR_PARSING_PRODUCT_DATA",
                "result": ''
            }


def main(pincode=None, keyword=None, product_id=None, product_url=None, page_number=0, offset=0):
    swiggy = SwiggyKeyword(pincode=pincode, keyword=keyword, product_id=product_id, product_url=product_url)

    check_cookie_exists = swiggy.cookie_exists(pincode=pincode)
    cookie_cache = False
    if check_cookie_exists:
        cookies = check_cookie_exists
        cookie_cache = True
    else:
        place = swiggy.pin_to_place()
        place_info = swiggy.place_id_to_lat_long(place['placeId'])
        cookies = swiggy.encode_cookie_value(address=place_info['address'], lat=place_info['lat'],
                                             long=place_info['long'])
    if keyword:
        swiggy.search_keyword(page_number=page_number, offset=offset)
        result = swiggy.parse_listing_page()
        result['requests'] = {'request_calls': swiggy.request_calls, 'total_requests': len(swiggy.request_calls),
                              'is_cookie_cached': cookie_cache}
        return result

    elif product_id or product_url:
        # store_id = swiggy.get_store_id(cookies=cookies)
        # print(store_id)
        swiggy.search_product(cookies=cookies)
        result = swiggy.parse_product_page()
        result['requests'] = {'request_calls': swiggy.request_calls, 'total_requests': len(swiggy.request_calls),
                              'is_cookie_cached': cookie_cache}
        return result
    else:
        return None

#
if __name__ == "__main__":
    print(json.dumps(main(pincode='560001', product_id='UMKU2L3JUI')))