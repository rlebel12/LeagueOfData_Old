"""
Basic interface for performing application functions
"""

from Vitals import *
from database import *
import updateDatabase as updb
import addWinStats
import charCache

# Used for the counting option listed below
def count():
    db = connect()
    crs = db.cursor()

    crs.execute('''SELECT COUNT(*) AS 'count' FROM players''')
    results = str(crs.fetchall()[0]['count'])
    print("Number of players being tracked: " + results)

    crs.execute('''SELECT COUNT(*) AS 'count' FROM matches''')
    results = str(crs.fetchall()[0]['count'])
    print("Number of matches stored (total): " + results)

    crs.execute('''SELECT COUNT(*) AS 'count' FROM matches WHERE patchMajor = %s AND patchMinor = %s''',(CURRENT_PATCH_MAJOR,CURRENT_PATCH_MINOR))
    results = str(crs.fetchall()[0]['count'])
    print("Number of matches stored (current patch): " + results)

    crs.close()
    db.close()
    time.sleep(2.5)

if __name__ == '__main__':
    while(1):
        numOptions = 7
        print("\nOptions: ")
        print("[1]: Add match data")
        print("[2]: Update Challenger and Master tiers")
        print("[3]: Update player information")
        print("[4]: Fill character tracker from matches")
        print("[5]: Count recorded matches and players")
        print("[6]: Fill character cache")
        print("[" + str(numOptions) + "]: Exit")

        choice = int(input("\nPlease enter a choice: "))
        while choice < 1 or choice > numOptions: choice = int(input("Invalid choice.  Please try again: "))
        if choice == 1:
            try:
                region = input("Select a region to gather stats for [NA, KR]: ").upper()
                while region not in ['NA','KR']:
                    region = input("Invalid region.  Please try again [NA, KR]: ").upper()
                addWinStats.main(region)
            except KeyboardInterrupt:
                pass
        elif choice == 2:
            try:
                print()
                for region in ['NA','KR']: updb.updateTopSumms(region)
            except:
                pass
        elif choice == 3:
            print()
            try:
                region = input("Select a region to gather stats for [NA, KR]: ").upper()
                while region not in ['NA','KR']:
                    region = input("Invalid region.  Please try again [NA, KR]: ").upper()
                updb.updateSumms(region)
            except KeyboardInterrupt:
                pass
        elif choice == 4:
            try:
                region = input("Select a region to gather stats for [NA, KR]: ").upper()
                while region not in ['NA','KR']:
                    region = input("Invalid region.  Please try again [NA, KR]: ").upper()
                addWinStats.matchesToTracker(region)
            except KeyboardInterrupt:
                pass
        elif choice == 5:
            count()
        elif choice == 6:
            charCache.main()
        elif choice == numOptions:
            sys.exit()
        print()
