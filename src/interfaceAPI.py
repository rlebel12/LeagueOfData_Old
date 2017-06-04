from Vitals import *
from database import *
import Queue

def updatePlayerRank(summList, player, found, queue, tier, baseRegion):
    db = connect()
    crs = db.cursor()
    updated = 0
    added = 0
    for entry in summList:
        div = entry['division']
        playerID = entry['playerOrTeamId']
        if playerID == player:
            found = 1
            queue.put(found)
        name = entry['playerOrTeamName']

        # Champion mastery stats, not currently in use, but functional
        '''url = "https://" + baseRegion + ".api.riotgames.com/championmastery/location/" + region + "/player/" + playerID + "/champions?api_key=" + KEY
        masteryData = getURL(url).json()
        keys = ['chestGranted','championPoints','playerId','championPointsUntilNextLevel','championPointsSinceLastLevel','lastPlayTime','tokensEarned']
        for i in range(len(masteryData)):
            for key in keys:
                if key in masteryData[i]: del masteryData[i][key]
        #masteryData = json.dumps(masteryData)'''
        action = addOrUpdateSummCRS(crs, playerID, name, tier, div, baseRegion, None)
        if action == 0: added+=1
        elif action == 1: updated+=1
    ##print(("Updated: " + str(updated))
    ##print(("Added: " + str(added))
    crs.close()
    db.close()

def getRanksFromLeague(region, player):
    queue = Queue.Queue()
    found = -1
    url = "https://" + region + ".api.pvp.net/api/lol/" + region + "/v2.5/league/by-summoner/" + player + "?api_key=" + KEY
    leagueData = getURL(url)
    if leagueData == None: return found
    league = leagueData.json()
    baseRegion = region
    if region in ['BR','OC','JP','NA','EUN','EUW','TR']: region = region + "1"
    for each in league[player]: # Only one loop
        if each['queue'] != 'RANKED_SOLO_5x5': continue
        #print(("Pulling data from league.  This might take a little while...")
        tier = each['tier']
        #print((tier)
        #print(("Number of entries: " + str(len(each['entries'])))

        # Prepare for threading
        threads = []
        arrs = threader(5,each['entries'])
        #print(("Creating threads to get player ranks in PID " + str(os.getpid()))
        for each in arrs:
            t = threading.Thread(target=updatePlayerRank, args=(each, player, found, queue, tier, baseRegion))
            #t.daemon = True
            threads.append(t)
            t.start()
        for t in threads: t.join()
        found = queue.get()
        '''
        for entry in each['entries']:
            div = entry['division']
            playerID = entry['playerOrTeamId']
            if playerID == player:
                found = 1
            name = entry['playerOrTeamName']

            # Champion mastery stats
            url = "https://" + baseRegion + ".api.riotgames.com/championmastery/location/" + region + "/player/" + playerID + "/champions?api_key=" + KEY
            masteryData = getURL(url).json()
            keys = ['chestGranted','championPoints','playerId','championPointsUntilNextLevel','championPointsSinceLastLevel','lastPlayTime','tokensEarned']
            for i in range(len(masteryData)):
                for key in keys:
                    if key in masteryData[i]: del masteryData[i][key]
            #masteryData = json.dumps(masteryData)
            #action = addOrUpdateSummCRS(crs, playerID, name, tier, div, baseRegion, masteryData)


            action = addOrUpdateSummCRS(crs, playerID, name, tier, div, baseRegion, None)
            if action == 0: added+=1
            elif action == 1: updated+=1
        #print(("Updated: " + str(updated))
        #print(("Added: " + str(added))
        '''

    return found
