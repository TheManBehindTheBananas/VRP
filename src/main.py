import pandas as pd
import numpy as np

import optimisation
import clustering
import depot_trips as dt
import plotting
import path_generation as path


#SETTINGS!
nodeData = pd.read_csv("data/VRPNodes115.csv")
car_photo_src = "yellowcar.png"
vehicleCapacity = 100

#calculated constants; used throughout
nodeCount = len(nodeData.values)
depots = nodeData.loc[nodeData["NodeType"]==0]
decidedRoute = [] #Lvl 1 competitor
decidedRouteWithBackTrips = []

#functions
def transform2Dto1D(route2D):
    oneDRoute = []
    for i in range(len(route2D)):
        for j in range(len(route2D[i])):
            oneDRoute.append(route2D[i][j])
    return oneDRoute

def distanceCalc(node1, node2):
    x1 = node1[0]
    y1 = node1[1]
    x2 = node2[0]
    y2 = node2[1]
    return ((x1 - x2)**2 + (y1-y2)**2)**0.5

def distanceMatrix(data):
    x = data["X"].values
    y = data["Y"].values
    nodeCount = len(nodeData.values)
    distances = np.zeros((nodeCount, nodeCount)) 
    for i in range(nodeCount):
        for j in range (nodeCount):
            euclideanD = distanceCalc((x[i],y[i]), (x[j],y[j]))
            distances[i][j] = distances[j][i] = euclideanD
    return distances
    
#Making distance matrix
distances = distanceMatrix(nodeData)

totalMinimumDist = None 
minNodeCode = None  #minNodeCode is the node number of the minimum node
for index, row in depots.iterrows(): #This is a comparison-purposed iteration
    totalRouteDist = 0#Lvl 1 metric, from lvl 3 best
    vehicleCapacityLeft = vehicleCapacity
    decidedRoute = decidedRouteWithBackTrips = [index]
    currentlyAt = decidedRouteWithBackTrips[-1]

    for index1, row1 in nodeData.iterrows(): #This is a repeat-purposed iteration
        minimumDist = None #Lvl 3 best
        currentlyAt = decidedRouteWithBackTrips[-1]
        if len(decidedRoute) - 1 >= nodeCount -len(depots["NodeNumber"].values):           #Stop code if all nodes are already accounted for; -1 because one depot (the starting depot) is included in decidedRoute
            break
        else:
            cannotServe = [] #Nodes in this list have demands which exceed vehicle capacity left
            minNodeCode, demandOfMinNode = path.chooseNextNode(currentlyAt, cannotServe, vehicleCapacityLeft, minimumDist)
            if minNodeCode: #This would be the last iteration of i
                decidedRoute.append(minNodeCode)
                decidedRouteWithBackTrips.append(minNodeCode)
                vehicleCapacityLeft -= path.demandOfMinNode
                try:
                    totalRouteDist += minimumDist #This try-except statement is to offset error where minimumdist is 0. Might arise in problematic execution, beware
                except TypeError:
                    pass
                currentlyAt = decidedRouteWithBackTrips[-1]
                if len(decidedRoute) > nodeCount - len(depots["NodeNumber"].values):
                    if currentlyAt not in depots["NodeNumber"].to_list():
                        path.chooseReturnDepot(currentlyAt)
                        vehicleCapacityLeft = vehicleCapacity
                    break
            if len(cannotServe) >= (nodeCount- len(depots) - (len(decidedRoute) -1)): #Cannot directly add trips back to decidedRoute as its len() is often used to find number of customers visited.
                path.calculatePath(currentlyAt, decidedRouteWithBackTrips, decidedRoute)

    if totalMinimumDist == None: 
        bestRouteNN = decidedRouteWithBackTrips
        totalMinimumDist = totalRouteDist
    elif totalMinimumDist != None:
        if totalMinimumDist > totalRouteDist and len(bestRouteNN)-1 >= nodeCount-len(depots["NodeNumber"].values):
            totalMinimumDist = totalRouteDist
            bestRouteNN = decidedRouteWithBackTrips
        else:
            pass

backtripRoutes = dt.splitRouteIntoAlternatingDepotTrips(depots, bestRouteNN)
             
dict1, nodeLabelsClustered = clustering.clusterRouted(8, 4, noisePoints="Address", vehicleCapacity=vehicleCapacity)

#calculates the 4 routes. may move to its own one in the future?
byDepotX, byDepotY = plotting.XYSplit(bestRouteNN)
nodeLabelListofRoute = plotting.labelDepots(bestRouteNN)
dist1 = path.calculate2DDistances(dt.splitRouteIntoAlternatingDepotTrips(depots, bestRouteNN))
plotting.plot_and_animate_route(
    byDepotX, byDepotY, nodeLabelListofRoute,
    "Path from Nearest Neighbour Algorithm",
    f"Route Distance: {dist1}", car_photo_src
)

byClusterX, byClusterY = plotting.XYSplit(dict1.get("route"))
orderedClusterLabs = plotting.labelClusterOrder(nodeLabelsClustered)
dist2 = dict1.get("distance")
plotting.plot_and_animate_route(
    byClusterX, byClusterY, orderedClusterLabs,
    "Path from DBSCAN Unsupervised Learning",
    f"Route Distance: {dist2}",
    car_photo_src
)

optimizedBacktripRoute = optimisation.twoOpt(backtripRoutes, 2000, "rojak")
twoOptedX, twoOptedY = plotting.XYSplit(transform2Dto1D(optimizedBacktripRoute))
nodeLabelListofRoute2 = plotting.labelDepots(transform2Dto1D(optimizedBacktripRoute))
dist3 = path.calculate2DDistances(optimizedBacktripRoute)
plotting.plot_and_animate_route(
    twoOptedX, twoOptedY, nodeLabelListofRoute2,
    "Path from Nearest Neighbour Algorithm Enhanced by Two Opt",
    f"Route Distance: {dist3}",
    car_photo_src
)

allIntegratedRoute = optimisation.twoOpt(optimisation.twoOpt(optimisation.twoOpt(dt.splitRouteIntoAllDepotTrips(depots,dict1.get("route")), 7000, "rojak"), 8000, "inter_route"), 1000, "intra_route")
allIntegratedX, allIntegratedY = plotting.XYSplit(transform2Dto1D(allIntegratedRoute))
nodeLabelListofRoute3 = plotting.labelDepots(transform2Dto1D(allIntegratedRoute))
dist4 = path.calculate2DDistances(allIntegratedRoute)
plotting.plot_and_animate_route(
    allIntegratedX, allIntegratedY, nodeLabelListofRoute3,
    "Integrated Solution",
    f"Route Distance: {dist4}",
    car_photo_src
)

print(f"""VRP Solver!

Nearest Neighbour Path:
f{dt.splitRouteIntoAlternatingDepotTrips(depots, bestRouteNN)}

___________________

Two-Opted Nearest Neighbour Path:
{optimizedBacktripRoute}

___________________

DBSCAN Path:
{dict1}

___________________

Integrated Solution Path:
{allIntegratedRoute}""")