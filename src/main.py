import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.cluster import DBSCAN
from matplotlib.offsetbox import OffsetImage, AnnotationBbox
import matplotlib.image as mpimg
import matplotlib.animation as animation

import src.optimisation as optimisation
import src.clustering as clustering
import src.depot_trips as dt


#To move together with the rest of the text eventually
print("VRP Solver!")

#SETTINGS!
nodeData = pd.read_csv("data/VRPNodes115.csv")
car_photo_src = "yellowcar.png"


#Have NN act as minimum viable product. Optimizations come separately in functions
nodeCount = len(nodeData.values)
xPoints = nodeData["X"].values
yPoints = nodeData["Y"].values
vehicleCapacity = int(input("Input Vehicular Capacity: "))

distances = np.zeros((nodeCount, nodeCount)) #Making distance matrix
for i in range(nodeCount):
    for j in range (nodeCount):
        euclideanD = ((xPoints[j] - xPoints[i])**2 + (yPoints[j] - yPoints[i])**2)**0.5
        distances[i][j] = euclideanD
        distances[j][i] = euclideanD

startPoint = 0
depots = nodeData.loc[nodeData["NodeType"]==0]
totalRouteDist = 0 #Lvl 1 metric, from lvl 3 best
totalMinimumDist = None
decidedRoute = [] #Lvl 1 competitor
decidedRouteWithBackTrips = []
minNodeCode = None


#Lvl 2 of iteration is a repeat-purposed one and does not compare anything for selection, simply has a purpose of executing lvl 3 iterations an appropriate number of times on different items



def chooseNextNode(currentLoc, cannotServeLocal, vehicleCapacityLeft, data=nodeData): #Cannot serve is those which have demands that cannot fit within capacity left
  #takes in the current location and the things you cant serve, edits demandOfMinNode, minNodeCode, and minimumDist


  #Nodes in cannotServe have demands which exceed vehicle capacity left
    global demandOfMinNode, minNodeCode, minimumDist #minNodeCode is the node number of the minimum node


    for index2, row2 in data.iterrows():  #This is a comparison-purposed iteration
      if row2["NodeType"] != 0 and row2["NodeNumber"] != currentLoc and row2["NodeNumber"] not in decidedRoute: #Do not consider this node if it is a depot, the current node or a node that has already been visited
          if (row2["Demand"] > vehicleCapacityLeft).any():
              cannotServeLocal.append(row2["NodeNumber"])
              continue


          #it would be more fun if they were one giant if else but this is technically better cause you save a lookup when it reaches the end of an "arm" but ughhh
          distanceToSuggested = distances[currentLoc][index2] #Lvl 3 competitor   #suggested refers to the suggestion of the loop not the best


          #yes its weird to check this every single iteration but its a small check and if you initialise first you gotta make sure its still valid and the performance gains cancel out
          if minimumDist == None: #If this is the first iteration
              minimumDist = distanceToSuggested
              minNodeCode = index2
              demandOfMinNode = row2["Demand"]


          elif minimumDist > distanceToSuggested: #distanceToSuggested beats previous minimumDist, becomes new minimumDist.
              minimumDist = distanceToSuggested
              minNodeCode = index2
              demandOfMinNode = row2["Demand"]
          else:
              pass #aka the suggestion is longer


def chooseReturnDepot(currentLoc, decidedRouteWithBackTrips=decidedRouteWithBackTrips):
    global vehicleCapacity, vehicleCapacityLeft, totalRouteDist, depots, distances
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
    vehicleCapacityLeft = vehicleCapacity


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


    vehicleCapacityLeftIfNotPath1 = vehicleCapacityLeft
    vehicleCapacityLeft = vehicleCapacity #gives max vehicle capacity for iteration since would visit depot first if takes path 1
    cannotServe = []
    chooseNextNode(currentLoc, cannotServe, vehicleCapacityLeft)
    path1Dist = minPathDist + minimumDist
    next31 = minNodeCode #next31 represents the third next node the vehicle would travel to if it takes path 1.
    minPathDist = None
    vehicleCapacityLeft = vehicleCapacityLeftIfNotPath1 #sets vehicleCapacityLeft to original since would not visit depot yet if takes path 2
    cannotServe = []
    chooseNextNode(currentLoc, cannotServe,vehicleCapacityLeft)
    next12 = minNodeCode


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
        routeList.append(next11)
        routeList.append(next21)
        routeList.append(next31)
        routeListOnlyCustomer.append(next21)
        routeListOnlyCustomer.append(next31)
        vehicleCapacityLeft = vehicleCapacity - nodeData.loc[nodeData["NodeNumber"] == next21]["Demand"] - nodeData.loc[nodeData["NodeNumber"] == next31]["Demand"]
    else:
        routeList.append(next12)
        routeList.append(next22)
        routeList.append(next32)
        routeListOnlyCustomer.append(next12)
        routeListOnlyCustomer.append(next32)
        vehicleCapacityLeft = vehicleCapacity - nodeData.loc[nodeData["NodeNumber"] == next32]["Demand"]
#Path 1:  CurrentLocation -- depot -- nextNode1 -- nextNode2. nextNode2 to be NN of nextNode1, which is NN of currentLocation
#Path 2: CurrentLocation -- nextNode1 -- depot -- nextNode2. nextNode 1 is nearest servicable node once a significant number of nodes cannot be serviced (ie capacityLeft < 8). nextNode2 is NN of depot that is not yet serviced


for index, row in depots.iterrows(): #This is a comparison-purposed iteration
    totalRouteDist = 0
    vehicleCapacityLeft = vehicleCapacity
    decidedRoute = []
    decidedRouteWithBackTrips = []
    decidedRoute.append(index)
    decidedRouteWithBackTrips.append(index)
    currentlyAt = decidedRouteWithBackTrips[-1]


    for index1, row1 in nodeData.iterrows(): #This is a repeat-purposed iteration
        minimumDist = None #Lvl 3 best
        currentlyAt = decidedRouteWithBackTrips[-1]
        if len(decidedRoute) - 1 >= nodeCount -len(depots["NodeNumber"].values):           #Stop code if all nodes are already accounted for; -1 because one depot (the starting depot) is included in decidedRoute
            break
        else:
            cannotServe = [] #Nodes in this list have demands which exceed vehicle capacity left
            minNodeCode = None
                ##Functioned-
            chooseNextNode(currentlyAt, cannotServe, vehicleCapacityLeft)
            if minNodeCode is not None: #This would be the last iteration of i
                    decidedRoute.append(minNodeCode)
                    decidedRouteWithBackTrips.append(minNodeCode)
                    vehicleCapacityLeft -= demandOfMinNode
                    try:
                        totalRouteDist += minimumDist #This try-except statement is to offset error where minimumdist is 0. Might arise in problematic execution, beware
                    except TypeError:
                        pass
                    currentlyAt = decidedRouteWithBackTrips[-1]
                    if len(decidedRoute)-1 >= nodeCount - len(depots["NodeNumber"].values):
                        if currentlyAt not in depots["NodeNumber"].to_list():
                            chooseReturnDepot(currentlyAt)
                        break
            else:
                pass


            if len(cannotServe) >= (nodeCount- len(depots) - (len(decidedRoute) -1)): #Cannot directly add trips back to decidedRoute as its len() is often used to find number of customers visited.
                calculatePath(currentlyAt, decidedRouteWithBackTrips, decidedRoute)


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
print(backtripRoutes)


def twoDtooneD(twoDRoute):
    oneDRoute = []
    for i in range(len(twoDRoute)):
        for j in range(len(twoDRoute[i])):
            oneDRoute.append(twoDRoute[i][j])
    return oneDRoute

#Useful tip: set(list) returns all unique values in list. didnt know lol



             
dict1, nodeLabelsClustered = clustering.clusterRouted(8, 4, noisePoints="Address", vehicleCapacity=vehicleCapacity)

#Plotting out route using matplotlib
def labelClusterOrder(labelsUnordered, dict1= dict1):
    orderedClusterLabels = []
    route = dict1.get("route")
    for node in route:
        orderedClusterLabels.append(labelsUnordered[node])
    return orderedClusterLabels

def labelDepots(route):
    listOut = []
    for node in route:
        if node in dt.depotList:
            listOut.append(0)
        else:
            listOut.append(1)
    return listOut
    
def XYSplit(route):
    X= []
    Y=[]
    for point in route:
        X.append(nodeData.loc[nodeData["NodeNumber"] == point]["X"])
        Y.append(nodeData.loc[nodeData["NodeNumber"] == point]["Y"])
    return X, Y

def interpolate_path(x_list, y_list, steps_per_segment=30):
    path_x, path_y = [], []
    for i in range(len(x_list) - 1):
        segment_x = np.linspace(x_list[i], x_list[i+1], steps_per_segment)
        segment_y = np.linspace(y_list[i], y_list[i+1], steps_per_segment)
        path_x.extend(segment_x)
        path_y.extend(segment_y)
    return path_x, path_y

#broken?
def plot_and_animate_route(x_coords, y_coords, node_labels, title, distance_text, car_src):
    path_x, path_y = interpolate_path(x_coords, y_coords)

    fig, ax = plt.subplots(figsize=(8, 5))
    ax.plot(x_coords, y_coords, linestyle='--', color='gray', alpha=0.5)
    ax.scatter(x_coords, y_coords, c=node_labels, zorder=2)
    ax.set_title(title)
    fig.text(0.5, 0.01, distance_text, horizontalalignment="center")

    car_img = mpimg.imread(car_src)  # Make sure file is in the same folder
    imagebox = OffsetImage(car_img, zoom=0.08)  # Adjust zoom as needed
    car = AnnotationBbox(imagebox, (path_x[0], path_y[0]), frameon=False)
    ax.add_artist(car)

    def update(frame):
        car.xybox = (path_x[frame], path_y[frame])
        return car,

    ani = animation.FuncAnimation(
        fig, update, frames=len(path_x), interval=5, blit=True
    )

    plt.show()





#more code?


byDepotX, byDepotY = XYSplit(bestRouteNN)
nodeLabelListofRoute = labelDepots(bestRouteNN)
dist1 = calculate2DDistances(dt.splitRouteIntoAlternatingDepotTrips(depots, bestRouteNN))

plot_and_animate_route(
    byDepotX, byDepotY, nodeLabelListofRoute,
    "Path from Nearest Neighbour Algorithm",
    f"Route Distance: {dist1}", car_photo_src
)

byClusterX, byClusterY = XYSplit(dict1.get("route"))
orderedClusterLabs = labelClusterOrder(nodeLabelsClustered)
dist2 = dict1.get("distance")
plot_and_animate_route(
    byClusterX, byClusterY, orderedClusterLabs,
    "Path from DBSCAN Unsupervised Learning",
    f"Route Distance: {dist2}",
    car_photo_src
)

optimizedBacktripRoute = optimisation.twoOpt(backtripRoutes, 2000, "rojak")
twoOptedX, twoOptedY = XYSplit(twoDtooneD(optimizedBacktripRoute))
nodeLabelListofRoute2 = labelDepots(twoDtooneD(optimizedBacktripRoute))
dist3 = calculate2DDistances(optimizedBacktripRoute)
plot_and_animate_route(
    twoOptedX, twoOptedY, nodeLabelListofRoute2,
    "Path from Nearest Neighbour Algorithm Enhanced by Two Opt",
    f"Route Distance: {dist3}",
    car_photo_src
)

allIntegratedRoute = optimisation.twoOpt(optimisation.twoOpt(optimisation.twoOpt(dt.splitRouteIntoAllDepotTrips(depots,dict1.get("route")), 7000, "rojak"), 8000, "inter_route"), 1000, "intra_route")
allIntegratedX, allIntegratedY = XYSplit(twoDtooneD(allIntegratedRoute))
nodeLabelListofRoute3 = labelDepots(twoDtooneD(allIntegratedRoute))
dist4 = calculate2DDistances(allIntegratedRoute)
plot_and_animate_route(
    allIntegratedX, allIntegratedY, nodeLabelListofRoute3,
    "Integrated Solution",
    f"Route Distance: {dist4}",
    car_photo_src
)

print(f"""Nearest Neighbour Path:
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

#Notes:

#Challenge to have vehicles serve noise points while transiting from node to depot if on the way.
#Challenge to try creating a k-opt algorithm? ie 2-way swap, 3-way swap, 4-way swap all customizable by an input parameter.

#Color the nodes by dbscan cluster on a separate scatter plot --- DONE!

#Hear me out guys --- I know this code structure is really stupid where there are just some try: x except: literally x with a small data tweak but its actually needed cuz for some reason sometimes python takes a 1x1 piece of data as a number, sometimes it takes it as a pandas series so i have to account for both 
#Animation done by ChatGPT LOL :)
#Status: Working!