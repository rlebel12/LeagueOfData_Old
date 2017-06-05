"""
Fills out charCache table with data summaries for use when clients make requests for champion data
"""

import pymysql

from Vitals import *
from database import *

# Continues buidling stat summary (existing dictionary of lists) with new stats (dictionary)
def createStatSummary(statSummary, newStats):
    for key in newStats:
        if key not in statSummary:
            statSummary[key] = [newStats[key]]
        else:
            statSummary[key].append(newStats[key])
    return statSummary

def createNewCharacterCharts(crs, results, group, timeTotal, winTotal, winCount):
    for row in results:
        champ = row['characterName']
        dur = row['duration']
        result = row['result']
        if result == 1: winCount = winCount+1
        if champ not in timeTotal:
            time = [dur]
            win = [result]
            timeTotal[champ] = time
            winTotal[champ] = win
        elif champ in timeTotal:
            timeTotal[champ].append(dur)
            winTotal[champ].append(result)
        return winCount

def setupGraph(group, flag, timeTotal, winTotal):
    for key in timeTotal:
        time = []
        win = []
        for i in range(len(timeTotal[key])):
            time.append(timeTotal[key][i])
            win.append(winTotal[key][i])
        (allGames,allWins) = partitionDuration(time, win)
        ratio = []
        for i in range(len(allGames)):
            if allGames[i] == 0: ratio.append(0)
            else: ratio.append(allWins[i]/allGames[i])
        return ratio, len(timeTotal[key])

# Splits a list of match durations and a list of match outcomes into groups based on match duration
def partitionDuration(time, win): #a:0-25, b: 25-30, c: 35-40, d: 40-45, e: 45+
    a,b,c,d,e=0,0,0,0,0
    aw,bw,cw,dw,ew=0,0,0,0,0
    for each in time:
        i = time.index(each)
        if 0<=each<1500:
            a+=1
            aw = aw + win[i]
        elif 1500<=each<1800:
            b+=1
            bw = bw+win[i]
        elif 1800<=each<2100:
            c+=1
            cw += win[i]
        elif 2100<=each<2400:
            d+=1
            dw += win[i]
        elif 2400<=each:
            e+=1
            ew += win[i]
    allGames = [a,b,c,d,e]
    allWins = [aw,bw,cw,dw,ew]
    return (allGames,allWins)

def createCharacterCharts(arr, group):
    #champDict = getIDChampDict()
    wantedStatKeys = ['kills','deaths','assists','totalDamageDealtToChampions','largestMultiKill','largestKillingSpree','towerKills','totalTimeCrowdControlDealt','goldEarned','minionsKilled','neutralMinionsKilledTeamJungle','neutralMinionsKilledEnemyJungle','totalHeal','totalDamageTaken']
    for region in ['KR','NA']:
        for characterName in arr:
            print("Updating " + characterName)
            #champId = int(champDict[characterName])
            db = connect()
            crs = db.cursor()
            matches = getCompMatchesByChampCRS(crs, CURRENT_PATCH_MAJOR, CURRENT_PATCH_MINOR,region,characterName)
            timeTotal = {}
            winTotal = {}
            statSummary = {}
            winCount = 0.0
            print("Matches this patch for " + characterName + ": " + str(len(matches)))
            if(len(matches)) != 0:
                for match in matches:
                    matchKey = match['matchKey']

                    query = '''
                    SELECT characterName, duration, result, stats FROM champMatchData
                    WHERE matchKey = %s AND characterName = %s;
                    '''
                    crs.execute(query,(matchKey,characterName))
                    results = crs.fetchall()
                    if len(results) != 0:
                        createStatSummary(statSummary, json.loads(results[0]['stats']))
                        winCount = createNewCharacterCharts(crs, results, group, timeTotal, winTotal, winCount)
                        #print(characterName + ": " + str(timeTotal) + ", " + str(winTotal))
                numMatches = len(statSummary['kills'])
                for key in statSummary.keys():
                    total = 0.0
                    for datum in statSummary[key]:
                        total+=datum
                    statSummary[key] = total/numMatches
                    #print(key + ": " + str(statSummary[key]))
                totalRatio = winCount / len(winTotal[characterName])
                #print(characterName + ": " + str(len(winTotal[characterName])) + " matches, " + str(winCount) + " wins. Ratio: " + str(totalRatio))
                data, length = setupGraph(group, True, timeTotal, winTotal)
                query = '''SELECT * FROM charCache WHERE characterName = %s AND patchMajor = %s AND patchMinor = %s AND region = %s'''
                crs.execute(query,(characterName, CURRENT_PATCH_MAJOR, CURRENT_PATCH_MINOR, region))
                results = crs.fetchall()
                statSummary = json.dumps(statSummary)
                if len(results) == 0:
                    query = '''INSERT INTO charCache (characterName, patchMajor, patchMinor, durWRSize, durWRStats, totalWRStats, statSummary, region) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)'''
                    crs.execute(query,(characterName, CURRENT_PATCH_MAJOR, CURRENT_PATCH_MINOR, length, str(data), totalRatio, statSummary, region))
                else:
                    query = '''UPDATE charCache SET durWRSize=%s, durWRStats=%s, totalWRStats=%s, statSummary=%s, lastUpdated=CURRENT_TIMESTAMP WHERE characterName=%s AND patchMajor = %s AND patchMinor = %s AND region = %s'''
                    crs.execute(query,(length, str(data), totalRatio, statSummary, characterName, CURRENT_PATCH_MAJOR, CURRENT_PATCH_MINOR, region))

            else:
                query = '''SELECT COUNT(*) FROM charCache WHERE characterName = %s AND patchMajor = %s AND patchMinor = %s AND region = %s'''
                crs.execute(query,(characterName, CURRENT_PATCH_MAJOR, CURRENT_PATCH_MINOR, region))
                results = crs.fetchall()[0]
                if results == 0:
                    query = '''INSERT INTO charCache(characterName, patchMajor, patchMinor, totalWRStats, region) VALUES (%s, %s, %s, %s, %s)'''
                    crs.execute(query,(characterName, CURRENT_PATCH_MAJOR, CURRENT_PATCH_MINOR, 0, region))
            crs.close()
            db.close()

if __name__ == '__main__':
    arrs = threader(10,champMasterList)
    group = 'COMPETITIVE'
    threads = []
    for each in arrs:
        t = threading.Thread(target=createCharacterCharts, args=(each, group))
        t.daemon = True
        threads.append(t)
        t.start()
    for t in threads: t.join()
    print("Done.")
