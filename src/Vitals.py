# Contains core functions for LeagueOfData application

import requests
import json
import os
import time
import datetime
import codecs
import sys
import numpy as np
import threading
import multiprocessing
from pathlib import Path

CURRENT_SEASON = 'PRESEASON2017'
CURRENT_PATCH_MAJOR = 7
CURRENT_PATCH_MINOR = 10
CURRENT_TIMESTAMP = "1495026000000" # Epoch milliseconds of above patch start time

# Protecting key from being published
keyDir = str(Path(os.getcwd()).parent.parent) + '\\KEY.txt'
try:
   f = open(keyDir, 'r')
   KEY = f.read()
   f.close()
except IOError: #For Linux
   keyDir = '/home/pi/KEY.txt'
   f = open(keyDir, 'r')
   KEY = f.read()
   f.close()

# Circular buffers for checing API key restraints; Currently not used, checking HTTP headers instead
minBuffer = [0] * 30000
secBuffer = [0] * 500
totalCalls = 0
def checkRateLimits():
    global minBuffer
    global secBuffer
    global totalCalls

    minIndex = totalCalls % 30000
    secIndex = totalCalls % 500

    minDelta = time.time() - minBuffer[minIndex]
    #print("10-Minute Delta: " + str(minDelta))
    while minDelta <= 600.0:
        timer =  600.0 - np.round(minDelta,2)
        print("Waiting for 10minBuffer: " + str(timer) + " seconds remaining.")
        time.sleep(600.0 - minDelta)
        minDelta = time.time() - minBuffer[minIndex]
    secDelta = time.time() - secBuffer[secIndex]
    #print("10-Second Delta: " + str(secDelta))
    while secDelta <= 10.0:
        timer = 10.0 - np.round(secDelta,2)
        print("Waiting for 10secBuffer: " + str(timer) + " seconds remaining.")
        time.sleep(10.0 - secDelta)
        secDelta = time.time() - secBuffer[secIndex]
    minBuffer[minIndex] = np.round(time.time(),2)
    secBuffer[secIndex] = np.round(time.time(),2)

#General getter for online JSON objects.  Keeps track of total calls and prints response codes
def getURL(url):
    global totalCalls
    global minBuffer
    global secBuffer
    #checkRateLimits()  # Using HTTP headers instead
    response = requests.get(url)
    totalCalls += 1

    #Double-checking rate limits using HTTP headers
    try:
        limitCount = response.headers['X-Method-Rate-Limit-Count']
        limitCount = limitCount.split(',')
        limits = []
        for each in limitCount:
            limits.append(each.split(':'))
        for each in limits:
            if each[0] == each[1]:
                if each[1] == '10':
                    print('About to hit 10-second rate limit.  Sleeping for 0.1 seconds.')
                    time.sleep(0.1)
                elif each[1] == '600':
                    print('About to hit 10-minute rate limit.  Sleeping for 10 seconds.')
                    time.sleep(10)
    except KeyError: pass

    if response.status_code == 403:
        print("Error 403.  Key potentially blacklisted.  Terminating process.")
        sys.exit()
    while response.status_code == 429:
        print("Rate limit reached (" + str(totalCalls) + " requests). X-Rate-Limit-Count: " + str(response.headers['X-Rate-Limit-Count']))
        if 'Retry-After' in response.headers:
            timer = int(response.headers['Retry-After'])
            if timer == 0: timer = 2
            print("Trying again in " + str(timer) + " seconds...")
            time.sleep(timer)
        else:
            print("Underlying service rate limit reached.  Trying again in 2 seconds...")
            time.sleep(2)
        checkRateLimits()
        response = requests.get(url)
        totalCalls += 1
    while response.status_code == 500 or response.status_code == 503:
        print("Riot-side error " + str(response.status_code) + " (" + str(totalCalls) + " requests).  Waiting 10 seconds, then trying again...")
        time.sleep(10)
        checkRateLimits()
        response = requests.get(url)
        totalCalls += 1
    if response.status_code == 404:
        print("404: Not Found.")
        return None
    while response.status_code != 200:
        print("Other error: " + str(response.status_code) + " (" + str(totalCalls) + " requests).  Trying again in 10 seconds...")
        print(url)
        time.sleep(10)
        checkRateLimits()
        response = requests.get(url)
        totalCalls += 1
    return response

#Stores JSON object to given location
def saveFile(path, name, format, data):
    completeName = os.path.join(path, name+"."+format)
    with open(completeName, 'w') as file:
        if format == "json": json.dump(data, file)
        else: file.write(data)

#Loads file from given directory.
def loadJSON(directory, file):
    directory = directory + "\\" + file + ".json"
    with open(directory) as file:
        data = json.load(file)
        return data

def getChampIDDict():
    return loadJSON(str(Path(os.getcwd()).parent) + "\data", 'champIdToName')

def getIDChampDict():
    return loadJSON(str(Path(os.getcwd()).parent) + "\data", 'champNameToId')

# Prepares groups of variables for threading (or multiprocessing)
def threader(numThreads, arrayToSplit):
    length = int(len(arrayToSplit)/numThreads)
    i = 0
    arrs = []
    while i != numThreads:
        j = i+1
        if j != numThreads:
            arrs.append(arrayToSplit[i*length:j*length])
        else:
            arrs.append(arrayToSplit[i*length:])
        i+=1
    return arrs

champMasterList = ['Xayah', 'Rakan', 'Aatrox', 'Ahri', 'Akali', 'Alistar', 'Amumu', 'Anivia', 'Annie', 'Ashe', 'Aurelion Sol', 'Azir', 'Bard', 'Blitzcrank', 'Brand', 'Braum', 'Caitlyn', 'Camille', 'Cassiopeia', "Cho'Gath", 'Corki', 'Darius', 'Diana', 'Dr. Mundo', 'Draven', 'Ekko', 'Elise', 'Evelynn', 'Ezreal', 'Fiddlesticks', 'Fiora', 'Fizz', 'Galio', 'Gangplank', 'Garen', 'Gnar', 'Gragas', 'Graves', 'Hecarim', 'Heimerdinger', 'Illaoi', 'Irelia', 'Ivern', 'Janna', 'Jarvan IV', 'Jax', 'Jayce', 'Jhin', 'Jinx', 'Kalista', 'Karma', 'Karthus', 'Kassadin', 'Katarina', 'Kayle', 'Kennen', "Kha'Zix", 'Kindred', 'Kled', "Kog'Maw", 'LeBlanc', 'Lee Sin', 'Leona', 'Lissandra', 'Lucian', 'Lulu', 'Lux', 'Malphite', 'Malzahar', 'Maokai', 'Master Yi', 'Miss Fortune', 'Mordekaiser', 'Morgana', 'Nami', 'Nasus', 'Nautilus', 'Nidalee', 'Nocturne', 'Nunu', 'Olaf', 'Orianna', 'Pantheon', 'Poppy', 'Quinn', 'Rammus', "Rek'Sai", 'Renekton', 'Rengar', 'Riven', 'Rumble', 'Ryze', 'Sejuani', 'Shaco', 'Shen', 'Shyvana', 'Singed', 'Sion', 'Sivir', 'Skarner', 'Sona', 'Soraka', 'Swain', 'Syndra', 'Tahm Kench', 'Taliyah', 'Talon', 'Taric', 'Teemo', 'Thresh', 'Tristana', 'Trundle', 'Tryndamere', 'Twisted Fate', 'Twitch', 'Udyr', 'Urgot', 'Varus', 'Vayne', 'Veigar', "Vel'Koz", 'Vi', 'Viktor', 'Vladimir', 'Volibear', 'Warwick', 'Wukong', 'Xerath', 'Xin Zhao', 'Yasuo', 'Yorick', 'Zac', 'Zed', 'Ziggs', 'Zilean', 'Zyra']

# ID for Cryce: 24137697
