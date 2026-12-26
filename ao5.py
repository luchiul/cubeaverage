# imports earlier functions
from mo3 import convert, finalConvert, calcMo3

# calculating the average
def calcAo5(times):
    # convert to centiseconds
    converted = []
    for t in times:
        converted.append(convert(t))

    # count the DNFs
    dnfCount = converted.count("DNF")

    # if 2 or more DNFs, DNF the average
    if dnfCount > 1:
        return "DNF"

    # drop the DNF
    if dnfCount == 1:
        converted.remove("DNF")
        # removes fastest
        fastest = min(converted)
        converted.remove(fastest)
        # convert 3 average times to cs for calculation
        middle3times = []
        for cs in converted:
            middle3times.append(finalConvert(cs))
        return calcMo3(middle3times)

    if dnfCount == 0:
        # set fastest and slowest
        fastest = min(converted)
        converted.remove(fastest)
        slowest = max(converted)
        converted.remove(slowest)
        # convert 3 average times to cs for calculation
        middle3times = []
        for cs in converted:
            middle3times.append(finalConvert(cs))
        return calcMo3(middle3times)
        