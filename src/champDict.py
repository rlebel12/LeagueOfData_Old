"""
Creates two dictionaries located in the bin/ directory mapping championIDs to champion names
"""

import inspect

from Vitals import *

def test():
    path = str(Path(os.getcwd()).parent) + '\data'
    champs = loadJSON(path, "champIdToName")
    x = input("Enter Champ ID: ")
    print(champs[x])
    print(type(champs[x]))

if __name__ == '__main__':
    url = "https://global.api.pvp.net/api/lol/static-data/na/v1.2/champion?api_key=" + KEY
    response = getURL(url).json()
    path = str(Path(os.getcwd()).parent) + "\data"
    nameToId = {}
    idToName = {}
    for each in response['data']:
        nameToId[response['data'][each]['name']] = response['data'][each]['id']
        idToName[response['data'][each]['id']] = response['data'][each]['name']
    saveFile(path, "champNameToId", "json", nameToId)
    saveFile(path, "champIdToName", "json", idToName)

    test()
