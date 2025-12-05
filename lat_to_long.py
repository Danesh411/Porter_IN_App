from swiggy import SwiggyKeyword

loc_data = SwiggyKeyword(input_address='Jio Centre, Mahalakshmi Complax, 302, Devarachikkanahalli Main Rd, Someswar Layout, Kaveri Nagar, Bilekahalli, Bengaluru, Karnataka 560076')
palce_id = loc_data.pin_to_place()['placeId']
print(palce_id)
lat_long = loc_data.place_id_to_lat_long(placeId=palce_id)
print(lat_long)
