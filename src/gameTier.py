from Vitals import *
import database as dbm
import datetime
import interfaceAPI

LAST_UPDATED_THRESHOLD = 7 # Summoners that haven't been updated in this many days must be updated

#Checks tier for ranked game by examining 'average' player rank.  Returns True if tier is at least Platinum
def gameTierCheck(matchId, region):
    db = dbm.connect()
    crs = db.cursor()
    avg = 0
    tot = 10
    masters = 0
    challengers = 0
    url = "https://" + region + ".api.pvp.net/api/lol/" + region + "/v2.2/match/" + str(matchId) + "?api_key=" + KEY
    response = getURL(url).json()
    for each in response['participantIdentities']:
        playerID = each['player']['summonerId']
        player = dbm.getSummCRS(crs, playerID, region)
        try:
            daysSince= datetime.datetime.now() - player[0]['lastUpdated']
            daysSince = daysSince.days
        except IndexError: daysSince = 999
        if len(player) == 0 or daysSince >= LAST_UPDATED_THRESHOLD:
            x = interfaceAPI.getRanksFromLeague(region, str(playerID))
            if x == -1:
                tot -= 1
                continue
            else:
                player = dbm.getSummCRS(crs, playerID, region)
                if len(player) == 0:
                    tot -= 1
                    continue
        player = player[0]
        tier = player['playerTier']
        div = player['playerDivision']

        if tier == 'BRONZE': avg += 0
        elif tier == 'SILVER': avg += 1
        elif tier == 'GOLD': avg += 2
        elif tier == 'PLATINUM': avg += 3
        elif tier == 'DIAMOND': avg += 4
        elif tier == 'MASTER':
            masters += 1
            avg += 5
        elif tier == 'CHALLENGER':
            challengers +=1
            avg += 5.25

        if div == "V": avg += 0
        elif div == "IV": avg += 0.2
        elif div == "III": avg += 0.4
        elif div == "II": avg += 0.6
        elif div == "I" and tier != "CHALLENGER" and tier != "MASTER": avg += 0.8

    crs.close()
    db.close()

    avg = avg/tot
    if masters>=5: return 'MASTER'
    if challengers>=5: return 'CHALLENGER'
    if 0<=avg<1: return 'BRONZE'
    elif 1<=avg<2: return 'SILVER'
    elif 2<=avg<3: return 'GOLD'
    elif 3<=avg<4: return 'PLATINUM'
    elif 4<=avg<5: return 'DIAMOND'
    elif 5<=avg<5.26: return 'MASTER'
    elif 5.26<=avg: return 'CHALLENGER'

'''
def gameTierCheck(matchId, region):
    db = dbm.connect()
    crs = db.cursor()
    avg = 0
    tot = 10
    masters = 0
    challengers = 0
    url = "https://" + region + ".api.pvp.net/api/lol/" + region + "/v2.2/match/" + str(matchId) + "?api_key=" + KEY
    response = getURL(url).json()
    for each in response['participantIdentities']:
        playerID = each['player']['summonerId']
        player = dbm.getSummCRS(crs, playerID, region)
        #print((player)
        z = datetime.datetime.now() - player[0]['lastUpdated']
        z = z.days
        #print((z)
        input()
        if len(player) == 0 or z >= LAST_UPDATED_THRESHOLD:
            x = interfaceAPI.getRanksFromLeague(region, str(playerID))
            if x == -1:
                tot -= 1
                continue
            else:
                player = dbm.getSummCRS(crs, playerID, region)
                if len(player) == 0:
                    tot -= 1
                    continue
        player = player[0]
        tier = player['playerTier']
        div = player['playerDivision']

        if tier == 'BRONZE': avg += 0
        elif tier == 'SILVER': avg += 1
        elif tier == 'GOLD': avg += 2
        elif tier == 'PLATINUM': avg += 3
        elif tier == 'DIAMOND': avg += 4
        elif tier == 'MASTER':
            masters += 1
            avg += 5
        elif tier == 'CHALLENGER':
            challengers +=1
            avg += 5.25

        if div == "V": avg += 0
        elif div == "IV": avg += 0.2
        elif div == "III": avg += 0.4
        elif div == "II": avg += 0.6
        elif div == "I" and tier != "CHALLENGER" and tier != "MASTER": avg += 0.8

    crs.close()
    db.close()

    avg = avg/tot
    if masters>=5: return 'MASTER'
    if challengers>=5: return 'CHALLENGER'
    if 0<=avg<1: return 'BRONZE'
    elif 1<=avg<2: return 'SILVER'
    elif 2<=avg<3: return 'GOLD'
    elif 3<=avg<4: return 'PLATINUM'
    elif 4<=avg<5: return 'DIAMOND'
    elif 5<=avg<5.26: return 'MASTER'
    elif 5.26<=avg: return 'CHALLENGER'
'''
