"""
Contains core functions for LeagueOfData application
"""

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
from pathlib import Path, PurePath

CURRENT_SEASON = 'PRESEASON2017'
CURRENT_PATCH_MAJOR = 7
CURRENT_PATCH_MINOR = 11
CURRENT_TIMESTAMP = "1496322000000" # Epoch milliseconds of above patch start time
LIMIT_10_SECOND = 500
LIMIT_10_MINUTE = 30000

# Protecting key from being published
#keyDir = str(Path(os.getcwd()).parent.parent) + '\\KEY.txt'
secretDir = str(Path(os.getcwd()).parent.parent)

def windowsDirToLinux(directory):
    directory = directory.split('\\')
    directory = '/'.join(directory)
    return directory

try:
   f = open(secretDir+'\\KEY.txt', 'r')
   KEY = f.read()
   f.close()
except IOError: #For Linux
   f = open(secretDir+'/KEY.txt', 'r')
   KEY = f.read()
   f.close()

# Object containing circular buffers used for respecting rate limits
class rateLimits:
    def __init__(self):
        self.minBuffer = [0] * LIMIT_10_MINUTE
        self.secBuffer = [0] * LIMIT_10_SECOND
        self.totalCalls = 0

    def checkLimits(self):
        totalCalls = self.totalCalls
        minBuffer = self.minBuffer
        secBuffer = self.secBuffer

        minIndex = totalCalls % LIMIT_10_MINUTE
        secIndex = totalCalls % LIMIT_10_SECOND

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
        self.minBuffer[minIndex] = np.round(time.time(),2)
        self.secBuffer[secIndex] = np.round(time.time(),2)
        self.totalCalls += 1
        print("TOTAL CALLS: " + str(self.totalCalls))

#General getter for online JSON objects.  Keeps track of total calls and prints response codes
def getURL(url):
    #global rateLimits
    #global totalCalls
    #global minBuffer
    #global secBuffer
    #rateLimits.checkLimits()  # Using HTTP headers instead
    #certPath = '/etc/ssl/certs/DigiCert_High_Assurance_EV_Root_CA.pem'
    '''try:
        response = requests.get(url)
    except:
        print("SSL error encountered.  Verification off.")
        response = requests.get(url, verify=False)'''
    response = requests.get(url, verify=False)
    #totalCalls += 1

    #Double-checking rate limits using HTTP headers
    try:
        limitCount = response.headers['X-Method-Rate-Limit-Count']
        limitCount = limitCount.split(',')
        limits = []
        for each in limitCount:
            limits.append(each.split(':'))
        if limitCount[0][0] == LIMIT_10_SECOND:
            print('About to hit 10-second rate limit.  Sleeping for 0.1 seconds.')
            print(response.headers['X-Method-Rate-Limit-Count'])
            time.sleep(0.1)
        if limitCount[1][0] == LIMIT_10_MINUTE:
                    print('About to hit 10-minute rate limit.  Sleeping for 10 seconds.')
                    print(response.headers['X-Method-Rate-Limit-Count'])
                    time.sleep(10)
    except KeyError: pass

    if response.status_code == 403:
        print("Error 403.  Key potentially blacklisted.  Terminating process.")
        sys.exit()
    while response.status_code == 429:
        print("Rate limit reached.  X-Rate-Limit-Count: " + str(response.headers['X-Rate-Limit-Count']))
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
        print("Riot-side error " + str(response.status_code) + ".  Waiting 10 seconds, then trying again...")
        time.sleep(10)
        #checkRateLimits()
        response = requests.get(url)
        #totalCalls += 1
    if response.status_code == 404:
        print("404: Not Found.")
        return None
    while response.status_code != 200:
        print("Other error: " + str(response.status_code) + ".  Trying again in 10 seconds...")
        time.sleep(10)
        #checkRateLimits()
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
    try:
        with open(directory) as file:
            data = json.load(file)
    except FileNotFoundError:
        directory = windowsDirToLinux(directory)
        with open(directory) as file:
            data = json.load(file)
    return data

def getChampIdToNameDict():
    return loadJSON(str(Path(os.getcwd()).parent) + "\data", 'champIdToName')

def getChampNameToIdDict():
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

champMasterList = list(getChampNameToIdDict().keys())

# ID for Cryce: 24137697
