"""
Name:    generic_utils.py
Purpose: Provide utility functions

Description:
Contains various utility functions to be used by the plugin
Should be as independent as possible from the rest of the code
"""

import os


PARAMETERS = {}  # Global dict to hold parameters

global block


def get_texture_path(complete_file_path, tex_num, scene):
    """ Gets the full texture path when given a file and its polygon texture number """
    file_path, file_name = complete_file_path.rsplit(os.sep, 1)
    props = scene.revolt

    # Checks if the loaded model is located in the custom folder
    folder = file_path.rsplit(os.sep, 1)[1]
    if folder == "custom":
        file_path = file_path.rsplit(os.sep, 1)[0]
        folder = file_path.rsplit(os.sep, 1)[1]

    if not os.path.isdir(file_path):
        print(f"Warning: Path is incorrect (not a directory) {file_path}")
        return None

    # The file is part of a car
    if props.prm_check_parameters and "parameters.txt" in os.listdir(file_path):
        complete_file_path = os.path.join(file_path, "parameters.txt")
        if complete_file_path not in PARAMETERS:
            PARAMETERS[complete_file_path] = read_parameters(complete_file_path)
        texture_page = PARAMETERS[complete_file_path]["tpage"].split(os.sep)[-1]

        return os.path.join(file_path, texture_page)

    # The file is part of a track
    elif is_track_folder(file_path):
        texture_page = int_to_texture(tex_num, folder.lower())
        return os.path.join(file_path, texture_page)
    else:
        return os.path.join(file_path, int_to_texture(tex_num, "dummy"))


def int_to_texture(tex_num, name=""):
    """ Retrieves the texture page's name from its associated number """
    suffix = chr(tex_num % 26 + 97)
    suffix2 = (tex_num // 26)
    if suffix2 > 0:
        suffix += chr(suffix2 + 96)
    return name + suffix + ".bmp"


def is_space(character):
    return character in [" ", "\t", "\n", ","]


def is_track_folder(path):
    """ Specifies if a given path points to a track folder """
    for f in os.listdir(path):
        if ".inf" in f:
            return True
    return False


def process_words(fd):
    """ Checks keywords and looks them up in the dispatcher dict to read them """
    struct = {}
    word = ""

    while word not in ["}", None]:

        word = read_word(fd)

        if word is None:
            return struct

        word = word.lower()

        if word in DISPATCHER:

            try:
                val = DISPATCHER[word](fd)
            except Exception as exception:
                val = None
                print(f"Error: Could not read {word}\n{exception}")
            if isinstance(val, dict):
                global block
                block = word

            if isinstance(val, dict) and word in struct:
                struct[word].update(val)
            else:
                struct[word] = val
        else:
            continue

    return struct


def read_3x3_float(fd):
    """ Reads nine words and interprets them as a float vector """
    return (
        read_float(fd), read_float(fd), read_float(fd),
        read_float(fd), read_float(fd), read_float(fd),
        read_float(fd), read_float(fd), read_float(fd)
    )


def read_ambivalent(fd):
    """ A hack for the dispatcher: Two keywords are called 'trans' """
    global block

    if block is None:
        return read_int(fd)
    elif block == "spinner":
        return read_vector_float(fd)
    else:
        return None


def read_bool(fd):
    """ Reads a word and interprets it as a boolean """
    bool_interpretation = ""
    ch = fd.read(1)

    while is_space(ch):
        ch = fd.read(1)

    while not is_space(ch):
        bool_interpretation += ch
        ch = fd.read(1)

    if bool_interpretation.lower() in ["true", "1", "yes"]:
        return True
    else:
        return False


def read_float(fd):
    """ Reads a word and interprets it as a float """
    float_interpretation = ""
    character = fd.read(1)

    while is_space(character):
        character = fd.read(1)

    while not is_space(character):
        float_interpretation += character
        character = fd.read(1)

    return float(float_interpretation)


def read_int(fd):
    """ Reads a word and interprets it as an integer """
    integer_interpretation = ""
    character = fd.read(1)

    while is_space(character):
        character = fd.read(1)

    while not is_space(character):
        integer_interpretation += character
        character = fd.read(1)

    return int(integer_interpretation)


def read_model(fd):
    """ Reads the model index and path """
    index = read_int(fd)
    path = read_path(fd)

    return {index: path}


def read_number_list(fd):
    """ Reads a list of numbers, e.g. 0-3 or 1, 2, 3"""
    number_list = ""
    character = fd.read(1)

    while character != "{":
        number_list += character
        character = fd.read(1)

    number_list = number_list.strip()

    if "," in number_list:
        number_list = [int(x) for x in number_list.split(",")]
    elif "-" in number_list:
        number_list = [int(x) for x in number_list.split("-")]
        number_list = list(range(number_list[0], number_list[1]))
    else:
        number_list = [int(x) for x in number_list]

    return number_list


def read_parameters(filepath):
    print("Reading {}...".format(filepath))
    with open(filepath) as fd:
        parameters = read_struct(fd)
        return parameters


def read_path(fd):
    """ Reads a path and replaces the separators with the native one """
    path = read_string(fd)
    path = path.replace("\\", os.sep)
    path = path.replace("/", os.sep)
    path = path.lower()
    if path == "none":
        print(f"Warning: No path to read (path is \"none\"")
        return None
    else:
        return path


def read_quintuple_float(fd):
    """ Reads five words and interprets them as a float vector """
    return read_float(fd), read_float(fd), read_float(fd), read_float(fd), read_float(fd)


def read_string(fd):
    """ Reads a word encased by " """
    string = ""
    character = fd.read(1)

    # Finds the " and advances the first letter of the string
    while not character == "\"":
        character = fd.read(1)
    character = fd.read(1)

    # Adds characters to the string until " has been reached
    while not character == "\"":
        string += character
        character = fd.read(1)
    fd.read(1)

    return string


def read_struct(fd):
    """ Reads a regular structure block encased by {} """
    # Skips to the first opening bracket
    character = fd.read(1)
    while character != "{":
        character = fd.read(1)

    struct = process_words(fd)

    return struct


def read_struct_numbered(fd):
    """ Reads a structure block introduced by a numbered list, encased by {} """
    struct = {}

    # Reads a number list, after this the fd is past the {
    number_list = read_number_list(fd)

    # Skips to the first opening bracket
    content = process_words(fd)

    for x in number_list:
        struct[x] = content

    return struct


def read_vector_float(fd):
    """ Reads three words and interprets them as a float vector """
    return read_float(fd), read_float(fd), read_float(fd)


def read_vector_int(fd):
    """ Reads three words and interprets them as an int vector """
    return read_int(fd), read_int(fd), read_int(fd)


def read_word(fd):
    """ Reads a word from the file (usually a keyword which is followed by a
        value or a block) """
    word = ""

    character = fd.read(1)

    if character == "":
        print(f"Warning: Can't read word, end of file reached")
        return None

    while is_space(character) and character != "":
        character = fd.read(1)

    # Skips comments
    while character == ";" and character != "":
        character = fd.read(1)

        # Checks for backwards compatible words
        if character not in [")", "\n"]:
            character = skip_line(fd)
        else:
            character = fd.read(1)

    while not is_space(character) and character != "":
        word += character
        character = fd.read(1)

    return word


def skip_line(fd):
    character = fd.read(1)
    while character != "\n" and character != '':
        character = fd.read(1)
    character = fd.read(1)
    return character


DISPATCHER = {
    # Car data and info
    "name": read_string,
    "besttime": read_bool,
    "selectable": read_bool,
    "cpuselectable": read_bool,
    "statistics": read_bool,
    "class": read_int,
    "rating": read_int,
    "obtain": read_int,
    "topend": read_float,
    "acc": read_float,
    "weight": read_float,

    "model": read_model,
    "tpage": read_path,
    "tcarbox": read_path,
    "tshadow": read_path,
    "coll": read_path,
    "shadowindex": read_int,
    "shadowtable": read_quintuple_float,
    "envrgb": read_vector_int,

    "steerrate": read_float,
    "steermod": read_float,
    "enginerate": read_float,
    "topspeed": read_float,
    "maxrevs": read_float,
    "downforcemod": read_float,
    "com": read_vector_float,
    "weapon": read_vector_float,
    "flippable": read_bool,
    "flying": read_bool,
    "clothfx": read_bool,

    "body": read_struct,
    "wheel": read_struct_numbered,
    "spring": read_struct_numbered,
    "pin": read_struct_numbered,
    "axle": read_struct_numbered,
    "spinner": read_struct,
    "aerial": read_struct,
    "ai": read_struct,
    "camattached": read_struct,

    # Misc./shared data
    "trans": read_ambivalent,
    "modelnum": read_int,
    "offset": read_vector_float,
    "mass": read_float,
    "grip": read_float,
    "staticfriction": read_float,
    "kineticfriction": read_float,

    # Body data
    "inertia": read_3x3_float,
    "gravity": read_float,
    "hardness": read_float,
    "resistance": read_float,
    "angres": read_float,
    "resmod": read_float,

    # Wheel data
    "offset1": read_vector_float,
    "offset2": read_vector_float,
    "ispresent": read_bool,
    "ispowered": read_bool,
    "isturnable": read_bool,
    "steerratio": read_float,
    "engineratio": read_float,
    "radius": read_float,
    "maxpos": read_float,
    "skidwidth": read_float,
    "toein": read_float,
    "axlefriction": read_float,

    # Spring data
    "length": read_float,
    "stiffness": read_float,
    "damping": read_float,
    "restitution": read_float,

    # Spinner data
    "axis": read_float,
    "angvel": read_float,

    # Aerial data
    "secmodelnum": read_int,
    "topmodelnum": read_int,
    "direction": read_vector_float,

    # AI data
    "underthresh": read_float,
    "underrage": read_float,
    "underfront": read_float,
    "underrear": read_float,
    "undermax": read_float,
    "overthresh": read_float,
    "overrange": read_float,
    "overmax": read_float,
    "overaccthresh": read_float,
    "overaccrange": read_float,
    "pickupbias": read_float,
    "blockbias": read_float,
    "overtakebias": read_float,
    "suspension": read_float,
    "aggression": read_float
}
