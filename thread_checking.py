import json
import pydash as _
import pandas as pd
from pathlib import Path
from datetime import datetime
from curl_cffi import requests
from geopy.exc import GeocoderTimedOut
from geopy.geocoders import Nominatim, ArcGIS
from concurrent.futures import ThreadPoolExecutor, as_completed

final_result = []

#TODO:: Pagesave conection path
try:
    PAGESAVE_PATH = Path("D:/Sharma Danesh/Feasiblility Task/porter_IN_feasibility/pagesave/29102025")
    PAGESAVE_PATH.mkdir(parents=True, exist_ok=True)
except Exception as e:
    print(e)

df = pd.read_excel("Banglore_location_inputs.xlsx")

def new_lat_lng(address):
    from swiggy import SwiggyKeyword
    loc_data = SwiggyKeyword(input_address=address)
    palce_id = loc_data.pin_to_place()['placeId']
    lat_long = loc_data.place_id_to_lat_long(placeId=palce_id)
    return lat_long["lat"], lat_long["long"]

def get_lat_long(address):

    geolocators = [
        Nominatim(user_agent="my_geocoder_app", timeout=20),
        ArcGIS(timeout=20)
    ]
    if "India" not in address:
        address += ", India"

    for geo in geolocators:
        try:
            location = geo.geocode(address)
            if location:
                return (location.latitude, location.longitude)
        except GeocoderTimedOut:
            continue
        except Exception as e:
            print(f"Error: {e}")
    return None

def process_row(row):
    fetch_id = row["ID"]
    origin = row["origin"]
    destination = row["destination"]

    #TODO:: pickup_lat_lng
    pickup_coordinates = new_lat_lng(origin)
    pickup_latitude, pickup_longitude = pickup_coordinates

    #TODO:: dropoff_lat_lng
    dropoff_coordinates = new_lat_lng(destination)
    dropoff_latitude, dropoff_longitude = dropoff_coordinates


    url = "https://customerapp-gateway.porter.in/customers/fetch_vehicles"
    params = {
        "geo_region_id": "3",
        "lat": str(pickup_latitude),
        "long": str(pickup_longitude)
    }
    headers = {
        "Accept": "*/*",
        "Accept-Charset": "UTF-8",
        "Accept-Encoding": "gzip",
        "app-session-id": "0a0b3aaf-bb11-423f-8888-9480b038f4bb",
        "auth-token": "ThF2kE7e1PGCas1H",
        "booking-session-id": "6b8d1ab7-b70d-4ac0-9ee1-f03622f53a94",
        "brand": "porter",
        "client-request-uuid": "2d671259-b061-4e3e-8e67-1705974e9852",
        "Connection": "Keep-Alive",
        "country": "in",
        "custom-app-version-code": "601",
        "geo-region-id": "3",
        "Host": "customerapp-gateway.porter.in",
        "host_type": "CAG",
        "installation-id": "75d6802b-3ab9-4815-9972-fac65d57b3cd",
        "login-id": "fc932f9e-c084-4759-b667-a343807ce471",
        "mobile": "9726149068",
        "preferred-languages": '{"app_language":"en"}',
        "source": "android",
        "User-Agent": "com.theporter.android.customerapp/6.45.1 Dalvik/2.1.0 (Linux; U; Android 12; SM-S9210 Build/PD1A.180720.030)",
        "version-name": "6.45.1"
    }

    vehicle_ids = []
    veh_det_response = requests.get(url, headers=headers, params=params)
    my_veh_det_json = veh_det_response.json()
    file_name1 = f"{fetch_id}_vehicle_details.html"
    full_path1 = PAGESAVE_PATH / file_name1
    with open(full_path1,'w',encoding="utf=8") as e:
        e.write(veh_det_response.text)

    main_ids_list = _.get(my_veh_det_json,"vehicles.on_demand","N/A")

    for ids in main_ids_list:
        vehicle_ids.append(_.get(ids,'id',"N/A"))

    #TODO:: vehicle price details....
    url = "https://porter.in/customers/on_demand/quotations"

    headers = {
        "Accept": "*/*",
        "Accept-Charset": "UTF-8",
        "Accept-Encoding": "gzip",
        "app-session-id": "0a0b3aaf-bb11-423f-8888-9480b038f4bb",
        "auth-token": "ThF2kE7e1PGCas1H",
        "booking-session-id": "6b8d1ab7-b70d-4ac0-9ee1-f03622f53a94",
        "brand": "porter",
        "client-request-uuid": "2afd8d75-56b5-4813-82a1-ce168d5cea4c",
        "Connection": "Keep-Alive",
        "Content-Type": "application/json",
        "country": "in",
        "custom-app-version-code": "601",
        "geo-region-id": "3",
        "Host": "porter.in",
        "host_type": "OMS",
        "installation-id": "75d6802b-3ab9-4815-9972-fac65d57b3cd",
        "login-id": "fc932f9e-c084-4759-b667-a343807ce471",
        "mobile": "9726149068",
        "preferred-languages": '{"app_language":"en"}',
        "source": "android",
        "User-Agent": "com.theporter.android.customerapp/6.45.1 Dalvik/2.1.0 (Linux; U; Android 12; SM-S9210 Build/PD1A.180720.030)",
        "version-name": "6.45.1"
    }

    payload = {
        "vehicle_ids": vehicle_ids,
        "order": {
            "customer_mobile": "9726149068",
            "geo_region_id": 3,
            "from_address_lat": pickup_latitude,
            "from_address_long": pickup_longitude,
            "to_address_lat": dropoff_latitude,
            "to_address_long": dropoff_longitude,
            "waypoints_attributes": [],
            "value_added_services": [],
            "payment_mode": "cash",
            "business_order_info": None,
            "use_porter_credits": False
        },
        "selected_vehicle_id": None,
        "service_type": "TRUCKS"
    }

    price_response = requests.post(url, headers=headers, data=json.dumps(payload), impersonate="tor145")
    my_price_response = price_response.json()
    file_name2 = f"{fetch_id}_vehicle_price.html"
    full_path2 = PAGESAVE_PATH / file_name2
    with open(full_path2,'w',encoding="utf=8") as e:
        e.write(price_response.text)

    vehicle_det_ids = _.get(my_veh_det_json,"vehicles.on_demand")
    for vehicle_det_id in vehicle_det_ids:
        veh_det_id = _.get(vehicle_det_id,"id","N/A")
        veh_det_display_name = _.get(vehicle_det_id,"display_name","N/A")
        veh_det_service_type = _.get(vehicle_det_id,"service_type","N/A")
        veh_det_capacity = _.get(vehicle_det_id,"capacity","N/A")
        veh_det_message = _.get(vehicle_det_id,"messages","N/A")
        veh_det_size = _.get(vehicle_det_id,"size","N/A")

        vehicle_price_ids = _.get(my_price_response, "vehicle_wise_quotations")
        for vehicle_price_id in vehicle_price_ids:
            if vehicle_price_id.get("vehicle_id") == veh_det_id:
                price_details_list = []
                price_dicts = _.get(vehicle_price_id,"bill_details.fare_breakup","N/A")
                net_price = _.get(vehicle_price_id,"bill_details.net_fare","N/A")
                time_duration = _.get(vehicle_price_id,"porter_duration_in_mins","N/A")
                for price_dict in price_dicts:
                    for price_ls in price_dict:
                        price_details_dict = {}
                        price_details_dict['price_type'] = _.get(price_ls,"title","N/A")
                        price_details_dict['price_value'] = _.get(price_ls,"value","N/A")
                        price_details_list.append(price_details_dict)
                total_price= _.get(vehicle_price_id,"bill_details.amount_payable","N/A")
                duration = _.get(vehicle_price_id,"porter_duration_in_mins","N/A")
                if total_price != "N/A":
                    # print(veh_det_display_name)
                    timestamp = datetime.now().strftime("%Y%m%dT%H:%M:%S")
                    item = {
                        'pickup address': origin,
                        'dropoff address': destination,
                        'vehicle': veh_det_display_name,
                        'vehicle type': veh_det_service_type,
                        'capacity display': veh_det_capacity,
                        'message': veh_det_message,
                        'size': veh_det_size,
                        'price details': price_details_list if price_details_list else "N/A",
                        'net price': net_price,
                        'total price': total_price,
                        'duration': time_duration,
                        'timestamp': timestamp
                    }
                    final_result.append(item)


if __name__ == '__main__':
    MAX_THREADS = 5
    with ThreadPoolExecutor(max_workers=MAX_THREADS) as executor:
        futures = [executor.submit(process_row, row) for _, row in df.iterrows()]

if final_result:
    OUTPUT_FILE = "porter_application_sample_29102025.xlsx"
    df = pd.DataFrame(final_result)
    df.to_excel(OUTPUT_FILE, index=False)
    print(f"📁 Excel saved: {OUTPUT_FILE} with {len(final_result)} items.")
else:
    print("❌ No menu items found to save.")