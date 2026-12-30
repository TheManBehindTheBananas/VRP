from main import nodeData, decidedRoute, decidedRouteWithBackTrips

#Lvl 2 of iteration is a repeat-purposed one and does not compare anything for selection, simply has a purpose of executing lvl 3 iterations an appropriate number of times on different items

def chooseNextNode(currentLoc, cannotServeLocal, vehicleCapacityLeft, minimumDist, data=nodeData): #Cannot serve is those which have demands that cannot fit within capacity left
  #takes in the current location and the things you cant serve, RETURNS! demandOfMinNode, minNodeCode, and minimumDist
  #Nodes in cannotServe have demands which exceed vehicle capacity left

    for index2, row2 in data.iterrows():  #This is a comparison-purposed iteration
      if row2["NodeType"] != 0 and row2["NodeNumber"] != currentLoc and row2["NodeNumber"] not in decidedRoute: #Do not consider this node if it is a depot, the current node or a node that has already been visited
          if (row2["Demand"] > vehicleCapacityLeft).any():
              cannotServeLocal.append(row2["NodeNumber"])
              continue


          #it would be more fun if they were one giant if else but this is technically better cause you save a lookup when it reaches the end of an "arm" but ughhh
          distanceToSuggested = distances[currentLoc][index2] #Lvl 3 competitor   #suggested refers to the suggestion of the loop not the best

          if minimumDist == None or (minimumDist > distanceToSuggested): #distanceToSuggested beats previous minimumDist, becomes new minimumDist.
              minimumDist = distanceToSuggested
              demandOfMinNode = row2["Demand"]
              minNodeCode =  index2
          else:
              pass #aka the suggestion is longer
    return minNodeCode, demandOfMinNode, minimumDist


def chooseReturnDepot(currentLoc, decidedRouteWithBackTrips=decidedRouteWithBackTrips):
    global totalRouteDist, depots, distances
    minDepotDist = None
    for depotIndex, depotRow in depots.iterrows():
        if minDepotDist is None:
            minDepotDist = distances[currentLoc][int(depotRow["NodeNumber"])]
            closestDepot = int(depotRow["NodeNumber"])
        elif minDepotDist > distances[currentLoc][int(depotRow["NodeNumber"])]:
            closestDepot = int(depotRow["NodeNumber"])
            minDepotDist = distances[currentLoc][int(depotRow["NodeNumber"])]
    totalRouteDist += distances[currentLoc][closestDepot]
    decidedRouteWithBackTrips.append(closestDepot)


def calculate2DDistances(backtripRoute, return1D = "False"):
    global distances #sorry thats yet another global variable ;(
    backtripRouteNaked = []
    for i in range(len(backtripRoute)):
        for j in range(len(backtripRoute[i])): #Address 2-dimensionality
            backtripRouteNaked.append(backtripRoute[i][j])
    previousNode = None
    itercount = -1
    for node in backtripRouteNaked: #1-dimension
        itercount +=1
        if previousNode == None:
            previousNode = node
            continue
        elif previousNode != None and previousNode == node:
            del backtripRouteNaked[itercount]
            itercount -= 1
    itercount = -1
    backtripRouteDist = 0
    for node in backtripRouteNaked:
        itercount +=1
        try:
            backtripRouteDist += distances[node][backtripRouteNaked[itercount+1]]
        except:
            continue
    if return1D == "True":
        return backtripRouteDist, backtripRouteNaked
    return backtripRouteDist

#CalculatePath functions now need to be double iterations because minimum distance is not just from currentlyAt to depot, but also then towards next node.
def calculatePath(currentLoc, routeList, routeListOnlyCustomer): #CurrentLocation -- depot -- nextNode1 -- nextNode2. nextNode2 to be NN of nextNode1, which is NN of currentLocation
    global vehicleCapacity, vehicleCapacityLeft, totalRouteDist, depots, decidedRouteWithBackTrips, distances, path1Dist, vehicleCapacity, vehicleCapacityLeft, minNodeCode
    minPathDist = None

    #finds the best depot to node combo
    for depotIndex, depotRow in depots.iterrows(): #minimum of first 3 steps
        for nextNodeIndex, nextNodeRow in nodeData.iterrows():
            distToDepotAndNodeAfter = distances[depotRow["NodeNumber"]][currentLoc] + distances[depotRow["NodeNumber"]][nextNodeRow["NodeNumber"]]
            if minPathDist is None:
                minPathDist = distToDepotAndNodeAfter
                next11 = depotRow["NodeNumber"]  #next node 1 for path 1
                next21 = nextNodeRow["NodeNumber"]  #next node 2 for path 1
            elif distToDepotAndNodeAfter < minPathDist:
                minPathDist = distToDepotAndNodeAfter
                next11 = depotRow["NodeNumber"] #next node 1 for path 1
                next21 = nextNodeRow["NodeNumber"]  #next node 2 for path 1

    #next31 represents the third next node the vehicle would travel to if it takes path 1.
    #gives max vehicle capacity for iteration since would visit depot first if takes path 1
    next31, _, minimumDist = chooseNextNode(currentLoc, [], vehicleCapacity, minimumDist)
    path1Dist = minPathDist + minimumDist
    next12, _, _ = chooseNextNode(currentLoc, [], vehicleCapacityLeft, minimumDist)

    minPathDist = None
    for depotIndex, depotRow in depots.iterrows():
        for nextNodeIndex, nextNodeRow in nodeData.iterrows():
            if minPathDist is None:
                minPathDist = distances[next12][depotRow["NodeNumber"]] + distances[depotRow["NodeNumber"]][nextNodeRow["NodeNumber"]]
                next22 = depotRow["NodeNumber"]
                next32 = nextNodeRow["NodeNumber"]
            elif minPathDist is not None and minPathDist > distances[next12][depotRow["NodeNumber"]] + distances[depotRow["NodeNumber"]][nextNodeRow["NodeNumber"]]:
                minPathDist = distances[next12][depotRow["NodeNumber"]] + distances[depotRow["NodeNumber"]][nextNodeRow["NodeNumber"]]
                next22 = depotRow["NodeNumber"]
                next32 = nextNodeRow["NodeNumber"]
    path2Dist = distances[currentLoc][next31] + minPathDist

    if path2Dist >= path1Dist:
        routeList.extend([next11, next21, next31])
        routeListOnlyCustomer.extend([next21, next31])
        vehicleCapacityLeft = vehicleCapacity - nodeData.loc[nodeData["NodeNumber"] == next21]["Demand"] - nodeData.loc[nodeData["NodeNumber"] == next31]["Demand"]
    else:
        routeList.extend([next12, next22, next32])
        routeListOnlyCustomer.extend([next12, next32])
        vehicleCapacityLeft = vehicleCapacity - nodeData.loc[nodeData["NodeNumber"] == next32]["Demand"]
#Path 1:  CurrentLocation -- depot -- nextNode1 -- nextNode2. nextNode2 to be NN of nextNode1, which is NN of currentLocation
#Path 2: CurrentLocation -- nextNode1 -- depot -- nextNode2. nextNode 1 is nearest servicable node once a significant number of nodes cannot be serviced (ie capacityLeft < 8). nextNode2 is NN of depot that is not yet serviced