from src.main import depots

#NOTE: the original name of depot trips were backtrips. note as such if it appears in the code 
depotList = [x for x in range(0, len(depots))]
def splitRouteIntoAlternatingDepotTrips(depots, route,lastChopped=0, itercounter=-1): #ky is addicted to global variables. These 2 werent even used outside of this function and the defining
    backtripRoutes = [] #this one was outside? might also be used tho so JUST IN CASE i will be returning all 3 of them. 👍
    addback = route[-1]
    addback2 = route[0]
    del route[-1]
    del route[0] #Dont want to have the route be split at the first and last depot. Might as well remove for the moment.
    depotList = [x for x in range(0, len(depots))]
    for node in route:
        itercounter +=1
        if int(node) in depotList:
            backtripRoutes.append(route[lastChopped:itercounter+1])
            lastChopped = itercounter
    route.append(addback)
    backtripRoutes.append(route[lastChopped:])


    backtripRoutes2 = []
    for i in range(len(backtripRoutes)):
        if i%2 == 0:
            backtripRoutes2.append(backtripRoutes[i])
   
    backtripRoutes = backtripRoutes2
    backtripRoutes.insert(0, [addback2] + backtripRoutes[0])
    del backtripRoutes[1]
    route.append(addback)
    route.insert(0,addback2)
    return backtripRoutes

def splitRouteIntoAllDepotTrips(depots, route, lastChopped=0, itercounter=-1):
    backtripRoutes = []
    addback = route[-1]
    addback2 = route[0]
    del route[-1]
    del route[0]
    
    depotList = [x for x in range(0, len(depots))]
    
    for node in route:
        itercounter += 1
        if int(node) in depotList:
            backtripRoutes.append(route[lastChopped:itercounter+1])
            lastChopped = itercounter
    
    route.append(addback)
    backtripRoutes.append(route[lastChopped:])
    
    # DON'T SKIP SEGMENTS - keep all of them
    # Remove the filtering logic that was causing nodes to be lost
    
    # Add back the first node to the first segment
    if len(backtripRoutes) > 0:
        backtripRoutes[0] = [addback2] + backtripRoutes[0]
    
    # Restore the original route
    route.insert(0, addback2)
    
    return backtripRoutes
#Status: FINALLY WORKING OMGS