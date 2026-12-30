from src.main import nodeData, vehicleCapacity, distances, depotList, DBSCAN, depots, chooseReturnDepot

def clusterMidpoint(clusterXYDF):
    totalX = 0
    totalY = 0
    for i in range(len(clusterXYDF)):
        totalX += clusterXYDF.iloc[i]["X"]
        totalY += clusterXYDF.iloc[i]["Y"]
   
    return [totalX/len(clusterXYDF), totalY/len(clusterXYDF)] #[X, Y]


def clusterOrders(clusteredList):
    clusterOrderList = []
    clusterMidpointList = []
    for i in range(len(clusteredList)):
        clusterMidpointList.append(clusterMidpoint(nodeData.loc[nodeData["NodeNumber"].isin(clusteredList[i])][["X","Y"]]))
    clusterMidpointDict = dict(zip([x for x in range(len(clusteredList))], clusterMidpointList))
    clusterOrderList.append(0) #This would be the cluster of index 0 in clusteredList
    for i in range(len(clusteredList)-1):
        minClustDist = None
        nearestCluster = None
        currentCluster = clusterOrderList[-1]
        currentClusterCoors = clusterMidpointDict.get(currentCluster)
        for key, value in clusterMidpointDict.items():
            potentialNextCoors = value
            if key in clusterOrderList:
                continue
            if minClustDist == None:
                minClustDist = ((currentClusterCoors[0] - potentialNextCoors[0])**2 + (currentClusterCoors[1] - potentialNextCoors[1])**2)**0.5
                nearestCluster = key
            elif minClustDist > ((currentClusterCoors[0] - potentialNextCoors[0])**2 + (currentClusterCoors[1] - potentialNextCoors[1])**2)**0.5:
                minClustDist = ((currentClusterCoors[0] - potentialNextCoors[0])**2 + (currentClusterCoors[1] - potentialNextCoors[1])**2)**0.5
                nearestCluster = key
       
        clusterOrderList.append(nearestCluster)
   
    return clusterOrderList #This list would always start with the first cluster (cluster 0)

def anyDistance(node1, node2):
    x1 = node1[0]
    y1 = node1[1]
    x2 = node2[0]
    y2 = node2[1]
    return ((x1 - x2)**2 + (y1-y2)**2)**0.5

#Technically this dbscan optimization can also be used as a minimum viable product since it generates a whole route to be  compared with that of NN
def clusterRouted(epsilon, min_samples, noisePoints = "Address", coordinates = nodeData[["X","Y"]], vehicleCapacity = vehicleCapacity, depotList = depotList, distances = distances):
    global totalRouteDist, vehicleCapacityLeft #Guys pls dont change this i rlly need this so that an above function can modify an internal variable here
    dbscanModel = DBSCAN(eps = epsilon, min_samples= min_samples)
    dbscanModel.fit(coordinates)
    catList = dbscanModel.labels_
    catsDict = dict(zip(nodeData["NodeNumber"], catList))
    collectiveClusterRoute = []
    if -1 in catList:
        nunique = len(set(catList)) - 1
    else:
        nunique = len(set(catList))
    clusteredList = []
    for i in range(nunique):
        list2 = []
        for key, value in catsDict.items(): #Oof apparently you cant just do key, value in catsDict, need to .items()
            if value == i:
                if key in depotList:
                    pass
                else:
                    list2.append(key)
        clusteredList.append(list2) #2D List of all customer nodes, dimensioned by cluster of dbscan
    #Starting depot will be depot closest to a core node
    coreNodesList = dbscanModel.core_sample_indices_
    minNodeToDepot = None
    for i in range(len(depots)):
        for j in coreNodesList:
            if j in depotList:
                continue
            if minNodeToDepot == None:
                startDepot = i
                startNode = j
                minNodeToDepot = distances[i][j]
            else:
                if minNodeToDepot > distances[i][j]:
                    startDepot = i
                    startNode = j
                    minNodeToDepot = distances[i][j]
                else:
                    continue
    totalRouteDist = 0
    vehicleCapacityLeft = vehicleCapacity
    iterno = -1
    for i in clusterOrders(clusteredList): 
        iterno+=1
        if i == 0:
            collectiveClusterRoute.append(startDepot)
            collectiveClusterRoute.append(startNode)
            totalRouteDist += distances[startDepot][startNode]
            vehicleCapacityLeft -= nodeData.loc[nodeData["NodeNumber"] == startNode]["Demand"]
            x = len(coordinates.iloc[[x for x in clusteredList[i]]]) -1
        coordinateSet = nodeData.iloc[[x for x in clusteredList[i]]]
        x = len(coordinateSet)
        clusterVisitLiao = []
        for j in range(x):
            currentlyAt = collectiveClusterRoute[-1]
            minNodeDist = None
            for node in coordinateSet["NodeNumber"].to_list():
                if node in collectiveClusterRoute:
                    continue
                if node in depotList:
                    continue
                if node in clusterVisitLiao:
                    continue
                
                node_demand = float(coordinateSet.loc[coordinateSet["NodeNumber"] == node]["Demand"].iloc[0])
                try:
                    if (node_demand > vehicleCapacityLeft).any():
                        chooseReturnDepot(currentlyAt, decidedRouteWithBackTrips=collectiveClusterRoute)
                        currentlyAt = collectiveClusterRoute[-1]
                        vehicleCapacityLeft = vehicleCapacity 
                except:
                     if node_demand > vehicleCapacityLeft:
                        chooseReturnDepot(currentlyAt, decidedRouteWithBackTrips=collectiveClusterRoute)
                        currentlyAt = collectiveClusterRoute[-1]
                        vehicleCapacityLeft = vehicleCapacity 
                if minNodeDist == None:
                    minNodeDist = distances[currentlyAt][node]
                    closestNode = node
                elif minNodeDist > distances[currentlyAt][node]:
                    minNodeDist = distances[currentlyAt][node]
                    closestNode = node

            try:
                totalRouteDist += minNodeDist
                node_demand = float(coordinateSet.loc[coordinateSet["NodeNumber"] == closestNode]["Demand"].iloc[0])
                vehicleCapacityLeft -= node_demand
                collectiveClusterRoute.append(closestNode)
                clusterVisitLiao.append(closestNode)
            except:
                pass

        try:
            if (vehicleCapacityLeft > 0.2*vehicleCapacity).any():
                pass
            else:
                try: #There will be no next cluster if it is the last cluster being serviced
                    nextClusterMP = clusterMidpoint(nodeData.loc[nodeData["NodeNumber"].isin(clusteredList[clusterOrders(clusteredList)[iterno+1]])][["X","Y"]]) #Takes time to understand yeah. Basically applies clusterMidpoint() and passes in the XY coordinate dataframe of all nodes in the NEXT cluster
                    minVar = None
                    for depot in depotList:
                        if minVar == None or minVar > (anyDistance(nodeData.loc[nodeData["NodeNumber"] == currentlyAt][["X","Y"]].to_list(), nodeData.loc[nodeData["NodeNumber"] == depot][["X","Y"]].to_list()) + anyDistance(nodeData.loc[nodeData["NodeNumber"] == depot][["X","Y"]].to_list(), nextClusterMP)):
                            minVar = anyDistance(nodeData.loc[nodeData["NodeNumber"] == currentlyAt][["X","Y"]].values.tolist(), nodeData.loc[nodeData["NodeNumber"] == depot][["X","Y"]].values.tolist()) + anyDistance(nodeData.loc[nodeData["NodeNumber"] == depot][["X","Y"]].to_list(), nextClusterMP)
                            bestDepot = depot
                        else:
                            continue
                except IndexError:
                    continue

                vehicleCapacityLeft = vehicleCapacity
                totalRouteDist += minVar
                collectiveClusterRoute.append(bestDepot)
        except:
            if vehicleCapacityLeft > 0.5*vehicleCapacity:
                pass
            else:
                try: #There will be no next cluster if it is the last cluster being serviced
                    nextClusterMP = clusterMidpoint(nodeData.loc[nodeData["NodeNumber"].isin(clusteredList[clusterOrders(clusteredList)[iterno+1]])][["X","Y"]]) #Takes time to understand yeah. Basically applies clusterMidpoint() and passes in the XY coordinate dataframe of all nodes in the NEXT cluster
                    minVar = None
                    for depot in depotList:
                        if minVar == None or minVar > (anyDistance(nodeData.loc[nodeData["NodeNumber"] == currentlyAt][["X","Y"]].to_list(), nodeData.loc[nodeData["NodeNumber"] == depot][["X","Y"]].to_list()) + anyDistance(nodeData.loc[nodeData["NodeNumber"] == depot][["X","Y"]].to_list(), nextClusterMP)):
                            minVar = anyDistance(nodeData.loc[nodeData["NodeNumber"] == currentlyAt][["X","Y"]].values.tolist(), nodeData.loc[nodeData["NodeNumber"] == depot][["X","Y"]].values.tolist()) + anyDistance(nodeData.loc[nodeData["NodeNumber"] == depot][["X","Y"]].to_list(), nextClusterMP)
                            bestDepot = depot
                        else:
                            continue
                except IndexError:
                    continue

                vehicleCapacityLeft = vehicleCapacity
                totalRouteDist += minVar
                collectiveClusterRoute.append(bestDepot)

    noiseNodes = [nodeData.iloc[index]["NodeNumber"] for index, category in enumerate(catList) if category == -1] #Wow i just realised enumerate(list) returns [(index, element)]
    if noisePoints == "Ignore":
        chooseReturnDepot(collectiveClusterRoute[-1], decidedRouteWithBackTrips=collectiveClusterRoute)
        nodesDitched = len(noiseNodes)
    elif noisePoints == "Address":
        nodesDitched = 0
        currentlyAt = collectiveClusterRoute[-1]
        for i in range(len(noiseNodes)):
            minVar = None
            best = None
            for j in noiseNodes:
                if j in collectiveClusterRoute:
                    continue
                node_demand = float(coordinateSet.loc[coordinateSet["NodeNumber"] == node]["Demand"].iloc[0])
                try:
                    if (node_demand > vehicleCapacityLeft).any():
                        chooseReturnDepot(currentlyAt, decidedRouteWithBackTrips=collectiveClusterRoute)
                        currentlyAt = collectiveClusterRoute[-1]
                        vehicleCapacityLeft = vehicleCapacity
                except:
                    if node_demand > vehicleCapacityLeft:
                        chooseReturnDepot(currentlyAt, decidedRouteWithBackTrips=collectiveClusterRoute)
                        currentlyAt = collectiveClusterRoute[-1]
                        vehicleCapacityLeft = vehicleCapacity
                if minVar == None or minVar > distances[currentlyAt][j]:
                    minVar = distances[currentlyAt][j]
                    best = j
                else:
                    continue
            try:
                totalRouteDist += minVar
                node_demand = float(nodeData.loc[nodeData["NodeNumber"] == best]["Demand"].iloc[0])
                vehicleCapacityLeft -= node_demand
                collectiveClusterRoute.append(best)
            except:
                continue
    print("Nodes Unserviced:", nodesDitched)
    return {"route": collectiveClusterRoute, "distance": totalRouteDist},dbscanModel.labels_
         
            #Right now (13/6/25 update) nothing is stopping the algorithm from carrying out nearest neighbour after the first iteration.
            #Things to add/improve:
            #1) After one cluster is complete, go back to strategic depot such that currentlyAt --- depot --- next cluster is minimized. Remember to refill capacity
            #2) Choose order of clusters by nearest neighbour, but for entire cluser. ie take midpoint of all points in each cluster, then nearest neighbour the midpoints to find out cluster order
            #3) Address points that are OUTSIDE of the cluster (noise points) (the category of these points are labelled as -1) (they do not count as a category in nunique)
            #14/6/25 --- DONE! Don't delete this, we need this for our journalling