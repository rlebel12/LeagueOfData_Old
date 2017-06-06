"""
Contains basic functions for performing database transactions
"""

import pymysql

from Vitals import *

def connect():
    retry = 0
    try:
        #print(("Trying to form connection...")
        try:
            with open(secretDir+'\\DB.txt','r') as f:
                lines = f.read().splitlines()
        except IOError:
            with open(secretDir+'/DB.txt','r') as f:
                lines = f.read().splitlines()
        host = lines[0]
        user = lines[1]
        port = int(lines[2])
        password = lines[3]
        db = lines[4]
        connection = pymysql.connect(host=host, user=user, port=port, password=password, db=db, cursorclass=pymysql.cursors.DictCursor, autocommit=True, charset='utf8')
    except:
        #print(("Connection failed.  Waiting 10 seconds, then trying again.")
        time.sleep(10)
        retry = 1
    if retry == 1: connection = connect()
    #print(("Returning connection.")
    return connection

def execute(*args):
    crs = args[0]
    query = args[1]
    print("Query: " + query)
    try:
        if len(args) > 2:
            crs.execute(query, args[2])
        else:
            crs.execute(query)
    except Exception as e:
        print(e)

#Adds generic summoner (i.e. not Master or Challenger tier) to database
def addSumm(crs, id, name, tier, div, region):
    champsPlayed = '{"1": 0, "2": 0, "3": 0, "4": 0, "5": 0, "6": 0, "7": 0, "8": 0, "9": 0, "10": 0, "11": 0, "12": 0, "13": 0, "14": 0, "15": 0, "16": 0, "17": 0, "18": 0, "19": 0, "20": 0, "21": 0, "22": 0, "23": 0, "24": 0, "25": 0, "26": 0, "27": 0, "28": 0, "29": 0, "30": 0, "31": 0, "32": 0, "33": 0, "34": 0, "35": 0, "36": 0, "37": 0, "38": 0, "39": 0, "40": 0, "41": 0, "42": 0, "43": 0, "44": 0, "45": 0, "48": 0, "50": 0, "51": 0, "53": 0, "54": 0, "55": 0, "56": 0, "57": 0, "58": 0, "59": 0, "60": 0, "61": 0, "62": 0, "63": 0, "64": 0, "67": 0, "68": 0, "69": 0, "72": 0, "74": 0, "75": 0, "76": 0, "77": 0, "78": 0, "79": 0, "80": 0, "81": 0, "82": 0, "83": 0, "84": 0, "85": 0, "86": 0, "89": 0, "90": 0, "91": 0, "92": 0, "96": 0, "98": 0, "99": 0, "101": 0, "102": 0, "103": 0, "104": 0, "105": 0, "106": 0, "107": 0, "110": 0, "111": 0, "112": 0, "113": 0, "114": 0, "115": 0, "117": 0, "119": 0, "120": 0, "121": 0, "122": 0, "126": 0, "127": 0, "131": 0, "133": 0, "134": 0, "136": 0, "143": 0, "150": 0, "154": 0, "157": 0, "161": 0, "163": 0, "164": 0, "201": 0, "202": 0, "203": 0, "222": 0, "223": 0, "236": 0, "238": 0, "240": 0, "245": 0, "254": 0, "266": 0, "267": 0, "268": 0, "412": 0, "420": 0, "421": 0, "427": 0, "429": 0, "432": 0}'
    insert = 'INSERT INTO players(playerID, playerName, playerTier, playerDivision, playerRegion, champsPlayed) VALUES (%s, %s, %s, %s, %s, %s);'
    execute(crs, insert, (id, name, tier, div, region, champsPlayed))

def addSummCRS(crs, id, name, tier, div, region, mastery):
    champsPlayed = '{"1": 0, "2": 0, "3": 0, "4": 0, "5": 0, "6": 0, "7": 0, "8": 0, "9": 0, "10": 0, "11": 0, "12": 0, "13": 0, "14": 0, "15": 0, "16": 0, "17": 0, "18": 0, "19": 0, "20": 0, "21": 0, "22": 0, "23": 0, "24": 0, "25": 0, "26": 0, "27": 0, "28": 0, "29": 0, "30": 0, "31": 0, "32": 0, "33": 0, "34": 0, "35": 0, "36": 0, "37": 0, "38": 0, "39": 0, "40": 0, "41": 0, "42": 0, "43": 0, "44": 0, "45": 0, "48": 0, "50": 0, "51": 0, "53": 0, "54": 0, "55": 0, "56": 0, "57": 0, "58": 0, "59": 0, "60": 0, "61": 0, "62": 0, "63": 0, "64": 0, "67": 0, "68": 0, "69": 0, "72": 0, "74": 0, "75": 0, "76": 0, "77": 0, "78": 0, "79": 0, "80": 0, "81": 0, "82": 0, "83": 0, "84": 0, "85": 0, "86": 0, "89": 0, "90": 0, "91": 0, "92": 0, "96": 0, "98": 0, "99": 0, "101": 0, "102": 0, "103": 0, "104": 0, "105": 0, "106": 0, "107": 0, "110": 0, "111": 0, "112": 0, "113": 0, "114": 0, "115": 0, "117": 0, "119": 0, "120": 0, "121": 0, "122": 0, "126": 0, "127": 0, "131": 0, "133": 0, "134": 0, "136": 0, "143": 0, "150": 0, "154": 0, "157": 0, "161": 0, "163": 0, "164": 0, "201": 0, "202": 0, "203": 0, "222": 0, "223": 0, "236": 0, "238": 0, "240": 0, "245": 0, "254": 0, "266": 0, "267": 0, "268": 0, "412": 0, "420": 0, "421": 0, "427": 0, "429": 0, "432": 0}'
    insert = 'INSERT INTO players(playerID, playerName, playerTier, playerDivision, playerRegion, champsPlayed, champMastery) VALUES (%s, %s, %s, %s, %s, %s, %s);'
    execute(crs, insert, (id, name, tier, div, region, champsPlayed, mastery))

def addOrUpdateSumm(id, name, tier, div, region):
    select = 'SELECT playerID FROM players WHERE playerID = %s AND playerRegion = %s LIMIT 1'
    db = connect()
    crs = db.cursor()

    execute(crs, select,(id,region))
    results = crs.fetchall()
    if len(results) == 0:
        addSummCRS(crs, id, name, tier, div, region)
        action = 0
    else:
        update = '''
        UPDATE players
        SET playerName = %s, playerTier = %s, playerDivision = %s
        WHERE playerID = %s AND playerRegion = %s
        '''
        execute(crs, update,(name,tier,div,id,region))
        action = 1
    crs.close()
    db.close()
    return action

def addOrUpdateSummCRS(crs, id, name, tier, div, region, mastery):
    select = 'SELECT playerID FROM players WHERE playerID = %s AND playerRegion = %s LIMIT 1'

    execute(crs, select,(id,region))
    results = crs.fetchall()
    if len(results) == 0:
        addSummCRS(crs, id, name, tier, div, region, mastery)
        action = 0
    else:
        # UPDATE THIS FOR CHAMP MASTERY LATER
        update = '''
        UPDATE players
        SET playerName = %s, playerTier = %s, playerDivision = %s, lastUpdated = %s, champMastery = %s
        WHERE playerID = %s AND playerRegion = %s
        '''
        execute(crs, update,(name,tier,div,datetime.datetime.now(),mastery,id,region))
        action = 1
    return action

def getSumm(id, region):
    db = connect()
    crs = db.cursor()
    query = '''
    SELECT * FROM players
    WHERE playerID = %s AND playerRegion = %s
    LIMIT 1
    '''
    execute(crs, query,(id,region))
    response = crs.fetchall()
    crs.close()
    db.close()
    return response

def getSummCRS(crs, id, region):
    query = '''
    SELECT * FROM players
    WHERE playerID = %s AND playerRegion = %s
    LIMIT 1
    '''
    execute(crs, query,(id,region))
    response = crs.fetchall()
    return response

#Returns list of all summoner IDs
def getSumms(crs, region):
    summList = []

    query = '''
    SELECT * FROM players
    WHERE playerRegion = %s
    '''
    execute(crs, query,(region))
    summs = crs.fetchall()
    for each in summs:
        summList.append(each['playerID'])
    return summList

#Returns list of all summoner IDs
def getSummsComp(crs, region):
    summList = []

    query = '''
    SELECT playerID FROM players
    WHERE playerRegion = %s AND (playerTier = 'CHALLENGER' OR playerTier = 'MASTER')
    ORDER BY CASE
	WHEN playerTier LIKE 'CHALLENGER' THEN 1
    WHEN playerTier LIKE 'MASTER' THEN 2
    WHEN playerTier LIKE 'DIAMOND' THEN 3
    ELSE 4
    END, lastUpdated ASC;
    '''
    execute(crs, query,(region))
    summs = crs.fetchall()
    for each in summs:
        summList.append(each['playerID'])
    return summList

def getSummsFromTier(crs,tier):
    summList = []

    query = '''
    SELECT * FROM players
    WHERE playerTier = %s
    '''
    execute(crs, query,(tier))
    for each in crs:
        summList.append(each['playerName'])
    return summList

#Returns list of all match IDs
def getMatches(crs):
    matchList = []

    query = '''
    SELECT * FROM matches
    ORDER BY matchID;
    '''

    execute(crs, query)
    matches = crs.fetchall()
    for each in matches:
        matchList.append(each['matchKey'])
    return matchList

def getCompMatches(region):
    db = connect()
    crs = db.cursor()
    query = '''
    SELECT matchKey, matchID, dateAdded FROM matches
    WHERE (matchRank = 'PLATINUM' OR matchRank = 'DIAMOND' OR matchRank = 'MASTER' OR matchRank = 'CHALLENGER')
    AND patchMajor = %s AND patchMinor = %s AND region = %s
    ORDER BY dateAdded DESC
    '''
    execute(crs, query,(CURRENT_PATCH_MAJOR,CURRENT_PATCH_MINOR,region))
    response = crs.fetchall()
    crs.close()
    db.close()
    return response

def getMatchDataCRS(crs, key):
    query = '''
    SELECT matchData from matches
    WHERE matchKey = %s
    LIMIT 1;
    '''
    execute(crs, query,(key))
    return json.loads(crs.fetchall()[0]['matchData'])

#Adds match to database
def addMatch(id, rank, patchMajor, patchMinor, region, data):
    db = connect()
    crs = db.cursor()
    insert = '''
    INSERT INTO matches(matchID, matchRank, patchMajor, patchMinor, region, matchData) VALUES (%s,%s,%s,%s,%s,%s);
    '''
    execute(crs, insert,(id, rank, patchMajor, patchMinor, region, data))
    crs.close()
    db.close()

def addMatchCRS(crs, id, rank, patchMajor, patchMinor, region, data, p):
    insert = '''
    INSERT INTO matches(matchID, matchRank, patchMajor, patchMinor, region, matchData,
    playerID_0, playerID_1, playerID_2, playerID_3, playerID_4, playerID_5,
    playerID_6, playerID_7, playerID_8, playerID_9, playerChamp_0, playerChamp_1,
    playerChamp_2, playerChamp_3, playerChamp_4, playerChamp_5, playerChamp_6, playerChamp_7,
    playerChamp_8, playerChamp_9) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s);
    '''
    execute(crs, insert,(id, rank, patchMajor, patchMinor, region, data,
    p[0][0], p[1][0], p[2][0], p[3][0], p[4][0], p[5][0], p[6][0], p[7][0], p[8][0], p[9][0],
    p[0][1], p[1][1], p[2][1], p[3][1], p[4][1], p[5][1], p[6][1], p[7][1], p[8][1], p[9][1]))
    return

#Checks to see if given match is already recorded in database
def checkMatchExists(id, region):
    db = connect()
    crs = db.cursor()

    query = '''
    SELECT matchID FROM matches
    WHERE matchID = %s AND region = %s
    LIMIT 1;
    '''
    execute(crs, query,(id, region))
    a = crs.fetchall()
    crs.close()
    db.close()
    if not a: return False
    else: return True

def checkMatchExistsCRS(crs, id, region):
    query = '''
    SELECT matchID FROM matches
    WHERE matchID = %s AND region = %s
    LIMIT 1;
    '''
    execute(crs, query,(id, region))
    a = crs.fetchall()
    if not a: return False
    else: return True

#Checks to see if given summoner is already recorded in database
def checkSummExists(crs, id, region):
    select = '''
    SELECT * FROM players
    WHERE playerID = %s AND playerRegion = %s
    LIMIT 1;
    '''

    execute(crs, select,(id, region))
    a = crs.fetchall()
    if not a: return False
    else: return True

#Returns all data for given MatchID
def getMatch(crs, key):
    select = '''
    SELECT * FROM matches
    WHERE matchKey = %s
    LIMIT 1;
    '''
    execute(crs, select,(key))
    match = crs.fetchall()
    return match[0]

def getMatchFromID(crs, id):
    select = '''
    SELECT * FROM matches
    WHERE matchID = %s
    LIMIT 1;
    '''
    execute(crs, select,(id))
    match = crs.fetchall()
    return match[0]

def getMatchBasicInfo(crs, id, region):
    query = '''
    SELECT matchKey, matchRank FROM matches
    WHERE matchID = %s AND region = %s
    LIMIT 1;
    '''
    execute(crs, query,(id,region))
    return crs.fetchall()[0]

def getSummTier(crs, id, region):
    getter = '''
    SELECT playerTier FROM players
    WHERE playerID = %s AND playerRegion = %s;
    '''

    execute(crs, getter,(id, region))
    tier = crs.fetchall()
    return tier[0]

def getSummDiv(crs, id, region):
    getter = '''
    SELECT playerDivision FROM players
    WHERE playerID = %s AND playerRegion = %s;
    '''

    execute(crs, getter,(id, region))
    div = crs.fetchall()
    return div[0]

def checkFullyAddedCharactersCRS(crs, key):
    query = '''
    SELECT COUNT(*) AS 'count' FROM champMatchData
    WHERE matchKey = %s GROUP BY matchKey
    '''
    execute(crs, query,(key))
    response = crs.fetchall()
    if len(response)>0:
        response = response[0]
        if response['count'] == 10: return True
    else: return False

def getChampMasteryCRS(crs, playerID, region, champID):
    query = '''SELECT champMastery FROM players WHERE playerID = %s AND playerRegion = %s'''
    execute(crs, query,(playerID,region))
    results = crs.fetchall()
    if len(results) != 0:
        results = json.loads(results[0]['champMastery'])
        for each in results:
            if each['championId'] != champID: continue
            return each['championLevel']

def getCompMatchesByChampCRS(crs, patchMajor, patchMinor, region, characterName):
    query = '''SELECT matchKey FROM matches WHERE (matchRank = 'DIAMOND' or matchRank = 'PLATINUM' or matchRank = 'MASTER' or matchRank = 'CHALLENGER') AND patchMajor = %s AND patchMinor = %s AND region = %s AND
    (playerChamp_0 = %s OR playerChamp_1 = %s OR playerChamp_2 = %s OR playerChamp_3 = %s OR playerChamp_4 = %s OR playerChamp_5 = %s OR
    playerChamp_6 = %s OR playerChamp_7 = %s OR playerChamp_8 = %s OR playerChamp_9 = %s)
    ORDER BY matchKey DESC;'''
    execute(crs, query,(CURRENT_PATCH_MAJOR, CURRENT_PATCH_MINOR, region, characterName, characterName, characterName, characterName, characterName, characterName, characterName, characterName, characterName, characterName))
    return crs.fetchall()
