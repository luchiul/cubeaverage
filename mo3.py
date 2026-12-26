# converting into centiseconds , e.g. 10.45 = 1045 & 1:10.45 = 7045
def convert(value):
    if value.strip().lower() == "dnf":
        return "DNF"
    else:
        # seperates minutes from the rest of the value, or sets it to 0
        if ":" in value:
            minutes, rest =  value.split(":")
        else:
            minutes = 0
            rest = value
        
        # removes dot and seperates seconds and frac
        if "." in value:
            seconds, frac = rest.split("." , 1)
        else:
            seconds = value
            frac = "00"
        
    # truncating to 2dp
    frac = frac.ljust(2, "0")[:2]

    # casting strings to integers for calculation
    minutes_int = int(minutes)
    seconds_int = int(seconds)
    frac_int = int(frac)

    # final formatting/conversion to centiseconds
    totalCS = (minutes_int * 60 + seconds_int) * 100 + frac_int
    return totalCS

# actually calculating the mean of 3
def calcMo3(times):
    converted = []
    
    # converts all of the times to cs and adds them to the list    
    for t in times:
        converted.append(convert(t))
    
    # checks for DNF
    if "DNF" in converted:
            return "DNF"
    else:
        # calculates the mean
        meanCS = round(sum(converted) / 3)
        return meanCS

def finalConvert(time):
    if time == "DNF":
        return "DNF"
    else:
        # getting centiseconds and total seconds
        cs = time % 100
        totalSeconds = time // 100

        # getting minutes and remaining seconds
        minutes = totalSeconds // 60
        seconds = totalSeconds % 60

        # format into normal number
        if minutes > 0:
            return f"{minutes}:{seconds:02d}.{cs:02d}"
        else:
            return f"{seconds}.{cs:02d}"
