from path_generation import calculate2DDistances
import numpy as np

bestRouteShared = None

#Optimization
def intraRoute(backTripRoute, n_iterations = 1000, bestRoute = bestRouteShared):
    for i in range(n_iterations):
            if len(backTripRoute) <3:
                continue
            initialDist, initial1D = calculate2DDistances(backTripRoute, return1D = "True")
            backTripRouteCopy = [trip.copy() for trip in backTripRoute] #Damn --- i never knew that .copy() on a 2D list only creates a copy of the outer list, inner lists are still shared. this is known as a shallow copy (vs deep copy as done here)
            randomNumber = np.random.randint(1, 10*len(backTripRoute))
            randomNumber2 = np.random.randint(1, len(backTripRoute[int(randomNumber/10)])-1)
            randomNumber3 = np.random.randint(1, len(backTripRoute[int(randomNumber/10)])-1)
            while randomNumber2 == randomNumber3:
                randomNumber3 = np.random.randint(1, len(backTripRoute[int(randomNumber/10)])-1)
            if randomNumber2 == randomNumber3:
                randomNumber3 = np.random.randint(1, len(backTripRoute[int(randomNumber/10)])-1)
            # Simple swap - no insert/delete needed
            backTripRoute[int(randomNumber/10)][randomNumber2], backTripRoute[int(randomNumber/10)][randomNumber3] = backTripRoute[int(randomNumber/10)][randomNumber3], backTripRoute[int(randomNumber/10)][randomNumber2]
            finalDist, final1D = calculate2DDistances(backTripRoute, return1D = "True")
            if finalDist < initialDist: 
                bestRoute = final1D
            else:  
                backTripRoute = backTripRouteCopy
                bestRoute = initial1D
    return backTripRoute

def inter_route(backTripRoute, bestRoute = bestRouteShared):
    for i in range(len(backTripRoute)):
            for j in range(len(backTripRoute)):
                if i == j:
                    continue
                else:
                    backTripRouteCopy = [trip.copy() for trip in backTripRoute]
                    initialDist, initial1D = calculate2DDistances(backTripRoute, return1D = "True")
                    swappedRoute1 = backTripRoute[i]
                    swappedRoute2 = backTripRoute[j]
                    backTripRoute.insert(i, swappedRoute2)
                    del backTripRoute[i+1]
                    backTripRoute.insert(j, swappedRoute1)
                    del backTripRoute[j+1]
                    finalDist, final1D = calculate2DDistances(backTripRoute, return1D = "True")
                    if initialDist > finalDist:
                        bestRoute = final1D
                    else:
                        backTripRoute = backTripRouteCopy
                        bestRoute = initial1D
    return backTripRoute

def twoOpt(backTripRoute, n_iterations = 1000, strategy = "intra_route"): #Intraroute only swaps within each backtrip. Interroute swaps entire backtrips. inter_and_intra_route mode does both
    if strategy == "intra_route":
        backTripRoute = intraRoute(backTripRoute, n_iterations)
    elif strategy == "inter_route":
        backTripRoute =inter_route(backTripRoute)
    elif strategy == "inter_and_intra_route":
        backTripRoute =intraRoute(backTripRoute, n_iterations)
        backTripRoute =inter_route(backTripRoute)
    return backTripRoute