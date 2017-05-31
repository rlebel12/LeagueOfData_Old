"""
This module is responsible for the data aggregation component of the application.
"""
from Vitals import *
from database import *
import updateDatabase as updb
import gameTier as gt
import threading

#Decodes teamId to index for list
def changeTeam(id):
    if id == 100: return 0
    if id == 200: return 1


# Inserts stats into champion winrate table, taking dictionary containing list of wanted stats
def addStats(stats):
    alreadyTracked = updb.getCharacterTuples()
    if len(alreadyTracked) == 0: alreadyTracked = []
    db = connect()
    crs = db.cursor()
    for each in stats:
        key = each['matchKey']
        lane = each['lane']
        champ = each['champion']
        dur = each['duration']
        win = each['win']
        playerId = each['playerId']
        champId = each['champId']
        newStats = {'matchKey': key, 'characterName': champ}
        if newStats not in alreadyTracked:
        #if True:
            try:
                statSummary = each['statSummary']
                print("Adding " + champ + " from " + str(key) + " to 'champMatchData'")
                # Get champs
                query = '''
                INSERT INTO champMatchData(matchKey, characterName, playerRole, duration, result, stats) VALUES(%s,%s,%s,%s,%s,%s)
                '''
                crs.execute(query,(key, champ, lane, dur, win, json.dumps(statSummary)))
                alreadyTracked.append(newStats)
            except KeyboardInterrupt:
                print("Error adding data to character tracker.")
                pass
        else:
            pass
            #print("Data for this match/character combination already recorded.")
    crs.close()
    db.close()
    return



# Retrieves stats for every player from given match, and returns stats
def getStats(id, region):
    if checkMatchExists(id, region) == False:
        print("Match data for " + str(id) + " does not exist.  Adding to database...")
        url = "https://" + region + ".api.riotgames.com/api/lol/" + region + "/v2.2/match/" + str(id) + "?includeTimeline=true&api_key=" + KEY
        try:
            response=getURL(url).json()
            players = []
            data = json.dumps(response)
            tier = gt.gameTierCheck(id, region) # THIS FUNCTION IS IMPORTANT
            version = response['matchVersion'].split('.')
            patchMajor = int(version[0])
            patchMinor = int(version[1])
            if patchMajor != CURRENT_PATCH_MAJOR or patchMinor != CURRENT_PATCH_MINOR:
                print("Game is not on current patch.")
                return -1, -1, -1

            champDict = getChampIdToNameDict()
            for each in response['participantIdentities']:
                playerID = each['player']['summonerId']
                part = each['participantId']
                for each2 in response['participants']:
                    if each2['participantId'] == part:
                        champID = each2['championId']
                        champName = champDict[str(champID)]
                        players.append((playerID,champName))
                        break
            db = connect()
            crs = db.cursor()
            addMatchCRS(crs, id, tier, patchMajor, patchMinor, region, data, players)
            crs.execute("SELECT matchKey FROM matches WHERE matchID = %s AND region = %s",(id,region))
            key = crs.fetchall()[0]['matchKey']
            crs.close()
            db.close()
            return response, tier, key
        except AttributeError:
            print("AttributeError")
            return -1,-1,-1
    else:
        db = connect()
        crs = db.cursor()
        print("Match data for " + str(id) + " already exists.  Loading...")
        #match = getMatchFromID(crs,id)
        #reader = codecs.getreader("utf-8")
        #data = json.loads(match['matchData'])
        matchInfo = getMatchBasicInfo(crs,id,region)
        tier = matchInfo['matchRank']
        key = matchInfo['matchKey']
        if checkFullyAddedCharactersCRS(crs,key) == False:
            data = getMatchDataCRS(crs,key)
            crs.close()
            db.close()
            return data, tier, key
        else:
            print("Fully added data, no need for pull matchData.")
            crs.close()
            db.close()
            return -1,-1,-1

# For a list of matches, retrieves data for each match (either from my DB or using Riot API).
# After retrieving data, parses out information to be used to track champion winrates.
def addWinStats(matches, region):
    allStats = []
    champsDict = getChampIdToNameDict()
    wantedStatKeys = ['kills','deaths','assists','totalDamageDealtToChampions','largestMultiKill','largestKillingSpree','towerKills','totalTimeCrowdControlDealt','goldEarned','minionsKilled','neutralMinionsKilledTeamJungle','neutralMinionsKilledEnemyJungle','totalHeal','totalDamageTaken']

    db = connect()
    crs = db.cursor()
    for each in matches:
        id = each
        response, tier, key = getStats(id, region)
        if response == -1: continue
        else:
            print("Getting data for " + str(key))
            '''roleCount = [None]*2
            for i in range(2):
                roleCount[i]={}
                roleCount[i]['TOP']=0
                roleCount[i]['JUNGLE']=0
                roleCount[i]['MIDDLE']=0
                roleCount[i]['BOTTOM']=0
                roleCount[i]['SUPPORT']=0'''
            for i in range(len(response['participants'])):
                participantData = response['participants'][i]
                dur = response['matchDuration']
                champId = participantData['championId']
                champ = champsDict[str(champId)]
                team = participantData['teamId']
                win = response['teams'][changeTeam(team)]['winner']
                participantID = participantData['participantId']
                for each1 in response['participantIdentities']:
                    if each1['participantId'] == participantID:      # These next few lines can probably just be replaced
                        playerID = each1['player']['summonerId']     # for using i as participantID
                        break
                lane = participantData['timeline']['lane']
                if participantData['timeline']['role'] == 'DUO_SUPPORT':
                    if lane == 'BOTTOM':
                        lane = "SUPPORT"
                    else:
                        lane = "JUNGLE"

                # For stat summary
                statSummary = {}
                originalStats = participantData['stats']
                for statKey in originalStats:
                    if statKey not in wantedStatKeys: continue
                    statSummary[statKey] = originalStats[statKey]

                #mastery = getChampMasteryCRS(crs,playerID,region,response['participants'][i]['championId'])
                #roleCount[win][lane] = roleCount[win][lane]+1
                stats = {'matchKey':key, 'champion': champ, 'duration':dur, 'win':win, 'lane': lane, 'playerId': playerID, 'champId': champId, 'statSummary': statSummary}
                allStats.append(stats)
            addStats(allStats)
    crs.close()
    db.close()

# Collects entire list of matches for given summoner starting from time defined in Vitals.py
def collectMatches(summonerID, region):
    newMatches = []
    url = "https://" + region + ".api.pvp.net/api/lol/" + region + "/v2.2/matchlist/by-summoner/" + str(summonerID) + "?beginTime=" + CURRENT_TIMESTAMP + "&api_key=" + KEY
    response = getURL(url).json()
    if response['totalGames'] == 0: return newMatches
    db = connect()
    crs = db.cursor()
    for i in range(len(response['matches'])):
        game = response['matches'][i]
        if str(game['queue']) != 'TEAM_BUILDER_RANKED_SOLO' or str(game['season']) != CURRENT_SEASON:
            pass
        else:
            print("Checking if match " + str(game['matchId']) + " already recorded.")
            exists = checkMatchExistsCRS(crs, str(game['matchId']), region)
            if exists == True:
                print("Data already recorded.")
                pass
            else:
                print("Adding match " + str(game['matchId']) + " to list of new matches.")
                newMatches.append(game['matchId'])
    crs.close()
    db.close()
    return newMatches

# Worker function for new threads (see below function)
def matchesToTrackerWorker(matchList,region):
    db = connect()
    crs = db.cursor()
    newMatches = []
    for each in matchList:
        x = checkFullyAddedCharactersCRS(crs, each['matchKey'])
        if x == False: newMatches.append(each['matchID'])
    print("Adding stats for new matches...\n")
    crs.close()
    db.close()
    addWinStats(newMatches, region)

# Used to parse data from collected matches that have not been added to champion
# winrate table
def matchesToTracker(region):
    print("Collecting matches...")
    response = getCompMatches(region)
    arrs = threader(6,response)
    threads = []
    for each in arrs:
        t = threading.Thread(target=matchesToTrackerWorker, args=(each,region))
        t.daemon = True
        threads.append(t)
        t.start()
    for t in threads: t.join()
    print("Done filling tracker.")

def processWorker(region, summList):
    for each in summList:
        try:
            print("Collecting new matches for " + str(each) + "...")
            newMatches = collectMatches(each, region)
            print("\nAdding stats for new matches...\n")
            addWinStats(newMatches, region)
            sys.stdout.flush()
        except KeyboardInterrupt:
            print("Ending process.")
            break
        except:
            print("Error encountered.  Moving to next summoner in list.")
            continue

# Start of data aggregation function, called by main module.  Gets list of high-rank summoners, and
# feeds portions of the list to four separatred processes
def main(region):
    db = connect()
    crs = db.cursor()
    summList = getSummsComp(crs,region)
    crs.close()
    db.close()
    procs = []
    arrs = threader(1,summList)
    for grouping in arrs:
        p = multiprocessing.Process(target=processWorker, args=(region, grouping,))
        procs.append(p)
        p.start()
    try:
        for each in procs: p.join()
    except KeyboardInterrupt:
        for p in procs: p.terminate()
