from geopy.geocoders import Nominatim, ArcGIS
from geopy.exc import GeocoderTimedOut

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

addresses = [

"Vakil Marina Layout, Bommanahalli, Bengaluru, Karnataka",
"Donald Enterprises, 72, 10 Cross, 1st Main Rd, Bharathi Layout, Balaji Nagar, S.G. Palya, Bengaluru, Karnataka 560029",
"Shri Gavi (Cave) Temple, VHGX+RPW, Cave Temple Rd, Pai Layout, Hulimavu, Bengaluru, Karnataka 560076",
"Begur Fort, Akshaya Residency, Akshayanagar, Bengaluru, Karnataka 560076",
"Lake Verandah Apartments, VJG7+FVF, Lake Verandahs, House of Hiranandani, Begur - Hulimavu Rd, Akshaya Gardens, Akshayanagar, Bengaluru, Karnataka 560068",
"Solus Jain Height, Bengaluru, Karnataka 560002",
"Xplod Garments, 57/1, 5th Cross Rd, Sudhama Nagar, Bengaluru, Karnataka 560027",
"Tipu Sultan's Summer Palace, XH5F+PFR, Tippu Sultan Palace Rd, Chamrajpet, Bengaluru, Karnataka 560018",
"Trauma and Emergency Care Centre, New Tharagupet, Bengaluru, Karnataka 560002",
"Hadid Signs - LED Sign Board | Signage Boards Manufacturers in Bangalore, 67, 1st Main Road, Opp Gangotri Apartment, Umarbagh Layout, Bengaluru, Karnataka 560078",
"Indian Music Experience Museum, Brigade Millenium Rd, JP Nagar 7th Phase, Bengaluru, Karnataka 560078",
"chickpet circle, XH9G+W87, Huriopet, Chickpet, Bengaluru, Karnataka 560053",
"OYO NAR Comforts Near KSR Railway station, Grand Krishna, 13, GK Temple St, opp. Vijayalaxmi theater, Basettypet, Huriopet, Chickpet, Bengaluru, Karnataka 560001",
"Chickpet street shopping, XH9G+JP7, Old Taluk Cutchery Rd, Ragipet, Anchepet, Chickpet, Bengaluru, Karnataka 560053",
"1498, Rashtrotthana Vidya Kendra, RASHTROTHANA VIDYA KENDRA, Banashankari 6th Stage 7th Block, Banashankari Stage 6, Banashankari, Bengaluru, Karnataka 560060",
"Omkara Ashrama Mahasamsthana, Omkar Hills, Srinivaspura, Bengaluru, Badamanavarathekaval, Karnataka 560060",
"Ds Max Supreme Block-A, Ds Max Supreme, 39, Uttarahalli Main Rd, Harsha Layout, Kengeri Satellite Town, Bengaluru, Karnataka 560060",
"Kengeri Dargah, VFRM+975, Kengeri, Bengaluru, Karnataka 560060",
"Kanaka Bhavana convention center, VFQV+GM6, Banashankari 6th Stage 9th Block, Jettigana Halli, Kodipalya, Bengaluru, Karnataka 560060",
"Hebbal Sri Shaneshwara Swami Temple, lake, Bellary Rd, below fly over, near to hebbal, Subramani Nagar, Hebbal, Bengaluru, Karnataka 560024",
"DMart RT Nagar, KHB Colony Main Rd, Hanumanthappa Layout, Sultanpalya, Hebbal, Bengaluru, Karnataka 560032",
"Sri Lakshmi Narasimha Swamy Temple, 3rd Cross Rd, Manorayana Palya, Hebbal, Bengaluru, Karnataka 560032",
"Game Theory RT Nagar - Dee Sports Academy, NO 26 & 27, D NAGARAJ LAYOUT KAVAL BYRASANDRA, POST, RT Nagar, Bengaluru, Karnataka 560032",
"Shri Aananda Lingeshwara Temple, 2HQW+44V, Steps to Ananda Lingeshwara Temple Rd, Sonnappa Layout, Ayyappa Layout, Hebbal, Bengaluru, Karnataka 560032",
"Bunts Sangha complex, 324, Chord Rd, Govindaraja Nagar Ward, Vijaya Nagar, Bengaluru, Karnataka 560040",
"Maruthi Mandir, 17th Cross Rd, Govindaraja Nagar Ward, PF Layout, Vijayanagar, Bengaluru, Karnataka 560040",
"SANJAR CREATION, Telecom Layout, Kempapura Agrahara, Bengaluru, Karnataka 560023",
"Insights IAS Bengaluru (Headquarters), Nanda Ashirwad, 3 Village Hyper Market, complex, Chandra Layout Main Rd, 2nd Block, Dwaraka Nagar, Maruthi Nagar, Attiguppe, Bengaluru, Karnataka 560040",
"Cinépolis Binnypet, Tank Bund Rd, Binny Pete, Jagajeevanram Nagar, Bengaluru, Karnataka 560026",
]

addresses = ["Shivranjani Flyover, Bimanagar, Ambawadi, Ahmedabad, Gujarat 380015, India","Westgate Business Bay, SG Hwy Vastrapur Station Rd, Makarba, near Sanand Chowkdi, Vejalpur, Ahmedabad, Gujarat 380051, India"]
for address in addresses:
    coordinates = get_lat_long(address)

    if coordinates:
        latitude, longitude = coordinates
        print(f"Address: {address}")
        print(f"Latitude: {latitude} Longitude: {longitude}")
    else:
        print(f"Could not find coordinates for the address: {address}")