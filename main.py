import time
import json
import pydash as _
import pandas as pd
from DrissionPage import ChromiumPage, ChromiumOptions

final_result = []

co = ChromiumOptions()
co.headless(True)
b = ChromiumPage(co)


tab = b.latest_tab
tab.listen.start("https://porter.in/fare_estimate_v4")

df = pd.read_csv("ahmedabad_porter_pairs.csv")
for index, row in df.iterrows():
    pickup_address = row["Pickup Address"]
    pickup_lat = row["Pickup Lat"]
    pickup_lng = row["Pickup Lng"]
    dropoff_address = row["Dropoff Address"]
    dropoff_lat = row["Dropoff Lat"]
    dropoff_lng = row["Dropoff Lng"]


    # tab.get("https://porter.in/two-wheelers/ahmedabad")
    tab.get("https://porter.in/trucks/ahmedabad")

    tab.wait.ele_displayed('xpath://input[@id="input-pickup"]')
    Pickup_add = tab.ele('xpath://input[@id="input-pickup"]')
    Pickup_add.click()
    Pickup_add.input(pickup_address)
    time.sleep(1)
    tab.actions.key_down("DOWN")
    tab.actions.key_down("ENTER")

    tab.wait.ele_displayed('xpath://input[@id="input-drop"]')
    Dropoff_add = tab.ele('xpath://input[@id="input-drop"]')
    Dropoff_add.click()
    Dropoff_add.input(dropoff_address)
    time.sleep(1)
    tab.actions.key_down("DOWN")
    tab.actions.key_down("ENTER")

    tab.wait.ele_displayed('xpath://input[@id="input-name"]')
    name = tab.ele('xpath://input[@id="input-name"]')
    name.click()
    name.input("Danesh")

    tab.wait.ele_displayed('xpath://input[@id="input-mobile"]')
    phone = tab.ele('xpath://input[@id="input-mobile"]')
    phone.click()
    phone.input("9726149068")

    tab.wait.ele_displayed('xpath://input[@id="requirement-dropdown"]')
    b_types = tab.ele('xpath://input[@id="requirement-dropdown"]')
    b_types.click()
    b_types = tab.ele('xpath://div/*[contains(text(),"personal")]')
    b_types.click()

    Submit_btn = tab.ele('xpath://button[@id="submit-button"]')
    Submit_btn.click()

    params_json = ''
    response_json = ''
    for reqs in tab.listen.steps():
        url = reqs.request.url
        params_json = reqs.request.params
        response_json = reqs.response.body
        break

    from_address_landmark = _.get(params_json,"from_address_landmark","N/A")
    from_address_lat = _.get(params_json,"from_address_lat","N/A")
    from_address_long = _.get(params_json,"from_address_long","N/A")

    to_address_landmark = _.get(params_json,"to_address_landmark","N/A")
    to_address_lat = _.get(params_json,"to_address_lat","N/A")
    to_address_long = _.get(params_json,"to_address_long","N/A")

    service_category = _.get(params_json,"service_category","N/A")


    main_vehicles_loop = _.get(response_json,"vehicles","N/A")

    for sub_vehicles_loop in main_vehicles_loop:

        item = {}

        vehicle_type = _.get(sub_vehicles_loop,"vehicle_type","N/A")
        capacity_display = _.get(sub_vehicles_loop,"capacity_display","N/A")
        size_display = _.get(sub_vehicles_loop,"size_display","N/A")
        base_fare_display = _.get(sub_vehicles_loop,"base_fare_display","N/A")
        base_fare = _.get(sub_vehicles_loop,"base_fare.value","N/A")

        item['from_address_landmark'] = from_address_landmark
        item['from_address_lat'] = from_address_lat
        item['from_address_long'] = from_address_long
        item['to_address_landmark'] = to_address_landmark
        item['to_address_lat'] = to_address_lat
        item['to_address_long'] = to_address_long
        item['service_category'] = service_category
        item['vehicle_type'] = vehicle_type
        item['capacity_display'] = capacity_display
        item['size_display'] = size_display
        item['base_fare_display'] = base_fare_display
        item['base_fare'] = base_fare
        print("Done")
        final_result.append(item)

import pandas as pd
OUTPUT_FILE = f"Porter_sample.xlsx"
df = pd.DataFrame(final_result)
df.to_excel(OUTPUT_FILE, index=False)
print(f"📁 Excel saved: {OUTPUT_FILE}")