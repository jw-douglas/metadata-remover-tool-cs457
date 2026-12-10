import os
import piexif
import shutil
from iptcinfo3 import IPTCInfo
import pyexiv2

gps_tags = {
    "EXIF": {
        "0th": {
            34853: "GPSTag",
        },
        "1st": {
            34853: "GPSTag",
        },
        "GPS": {
            0: "GPSVersionID",
            1: "GPSLatitudeRef",
            2: "GPSLatitude",
            3: "GPSLongitudeRef",
            4: "GPSLongitude",
            5: "GPSAltitudeRef",
            6: "GPSAltitude",
            7: "GPSTimeStamp",
            8: "GPSSatellites",
            9: "GPSStatus",
            10: "GPSMeasureMode",
            11: "GPSDOP",
            12: "GPSSpeedRef",
            13: "GPSSpeed",
            14: "GPSTrackRef",
            15: "GPSTrack",
            16: "GPSImgDirectionRef",
            17: "GPSImgDirection",
            18: "GPSMapDatum",
            19: "GPSDestLatitudeRef",
            20: "GPSDestLatitude",
            21: "GPSDestLongitudeRef",
            22: "GPSDestLongitude",
            23: "GPSDestBearingRef",
            24: "GPSDestBearing",
            25: "GPSDestDistanceRef",
            26: "GPSDestDistance",
            27: "GPSProcessingMethod",
            28: "GPSAreaInformation",
            29: "GPSDateStamp",
            30: "GPSDifferential",
            31: "GPSHPositioningError",
        },
    },
    "XMP": {
        "exif": [
        "GPSVersionID",
        "GPSLatitude",
        "GPSLongitude",
        "GPSAltitude",
        "GPSAltitudeRef",
        "GPSDateTime",
        "GPSAreaInformation",
        "GPSDestBearing",
        "GPSDestBearingRef",
        "GPSDestDistance",
        "GPSDestDistanceRef",
        "GPSDestLatitude",
        "GPSDestLongitude",
        "GPSDifferential",
        "GPSDOP",
        "GPSHPositioningError",
        "GPSImgDirection",
        "GPSImgDirectionRef",
        "GPSMapDatum",
        "GPSMeasureMode",
        "GPSProcessingMethod",
        "GPSSatellites",
        "GPSSpeed",
        "GPSSpeedRef",
        "GPSStatus",
        "GPSTrack",
        "GPSTrackRef",
    ],

    "Iptc4xmpCore": [
        "Location",
        "CountryCode",
    ],

    "Iptc4xmpExt": [
        "LocationCreated",
        "LocationShown",
    ],

    "photoshop": [
        "City",
        "State",
        "Country",
    ],

    "cell": [
        "CellTowerID",
        "CellGlobalID",
        "LocationAreaCode",
        "MobileCountryCode",
        "MobileNetworkCode",
        "CellR",
    ],
    },
    "IPTC": {
        26: "content location code",
        27: "content location name",
        90: "city",
        92: "sub-location",
        95: "province/state",
        100: "country/primary location code",
        101: "country/primary location name",
    }
}

date_tags = {
    "EXIF": {
        "0th": {
            306: "DateTime",
            34858: "TimeZoneOffset",
            36880: "OffsetTime",
            50971: "PreviewDateTime",
        },
        "1st": {
            306: "DateTime",
        },
        "Exif": {
            36867: "DateTimeOriginal",
            36868: "DateTimeDigitized",
            36880: "OffsetTime",
            36881: "OffsetTimeOriginal",
            36882: "OffsetTimeDigitized",
            37520: "SubSecTime",
            37521: "SubSecTimeOriginal",
            37522: "SubSecTimeDigitized",
        },
    },
    "XMP": {
        "exif": [
        "DateTimeOriginal",
        "DateTimeDigitized",
    ],

    "xmp": [
        "CreateDate",
        "ModifyDate",
        "MetadataDate",
    ],

    "photoshop": [
        "DateCreated",
    ],

    "tiff": [
        "DateTime",
    ],

    "acdsee": [
        "DateTime",
    ],
    },
    "IPTC": {
        30: "release date",
        35: "release time",
        37: "expiration date",
        38: "expiration time",
        47: "reference date",
        55: "date created",
        60: "time created",
        62: "digital creation date",
        63: "digital creation time",
    }
}

camera_tags = {
    "EXIF": {
         "0th": {
            11: "ProcessingSoftware",
            270: "ImageDescription",
            271: "Make",
            272: "Model",
            305: "Software",
            315: "Artist",
            316: "HostComputer",
            33423: "BatteryLevel",
            33432: "Copyright",
            37393: "ImageNumber",
            40091: "XPTitle",
            40092: "XPComment",
            40093: "XPAuthor",
            40094: "XPKeywords",
            40095: "XPSubject",
            50708: "UniqueCameraModel",
            50709: "LocalizedCameraModel",
            50735: "CameraSerialNumber",
            50736: "LensInfo",
        },
        "1st": {
            11: "ProcessingSoftware",
            271: "Make",
            272: "Model",
            305: "Software",
            315: "Artist",
            316: "HostComputer",
            33432: "Copyright",
        },
        "Exif": {
            33434: "ExposureTime",
            33437: "FNumber",
            34850: "ExposureProgram",
            34852: "SpectralSensitivity",
            34855: "ISOSpeedRatings",
            34864: "SensitivityType",
            34865: "StandardOutputSensitivity",
            34866: "RecommendedExposureIndex",
            34867: "ISOSpeed",
            37377: "ShutterSpeedValue",
            37378: "ApertureValue",
            37379: "BrightnessValue",
            37380: "ExposureBiasValue",
            37381: "MaxApertureValue",
            37382: "SubjectDistance",
            37383: "MeteringMode",
            37384: "LightSource",
            37385: "Flash",
            37386: "FocalLength",
            37396: "SubjectArea",
            37500: "MakerNote",
            37510: "UserComment",
            41483: "FlashEnergy",
            41484: "SpatialFrequencyResponse",
            41486: "FocalPlaneXResolution",
            41487: "FocalPlaneYResolution",
            41488: "FocalPlaneResolutionUnit",
            41493: "ExposureIndex",
            41495: "SensingMethod",
            41985: "CustomRendered",
            41986: "ExposureMode",
            41987: "WhiteBalance",
            41988: "DigitalZoomRatio",
            41989: "FocalLengthIn35mmFilm",
            41990: "SceneCaptureType",
            41991: "GainControl",
            41992: "Contrast",
            41993: "Saturation",
            41994: "Sharpness",
            41995: "DeviceSettingDescription",
            41996: "SubjectDistanceRange",
            42016: "ImageUniqueID",
            42032: "CameraOwnerName",
            42033: "BodySerialNumber",
            42034: "LensSpecification",
            42035: "LensMake",
            42036: "LensModel",
            42037: "LensSerialNumber",
        },
    },
    "XMP": {
        "tiff": [
        "Make",
        "Model",
        "Artist",
        "Software",
    ],

    "exif": [
        "MakerNote",
        "ImageUniqueID",
        "CameraSerialNumber",
        "ExposureTime",
        "FNumber",
        "ExposureProgram",
        "ISOSpeedRatings",
        "ShutterSpeedValue",
        "ApertureValue",
        "BrightnessValue",
        "ExposureBiasValue",
        "MaxApertureValue",
        "MeteringMode",
        "LightSource",
        "Flash",
        "FocalLength",
        "SubjectDistance",
        "LensSpecification",
        "LensMake",
        "LensModel",
        "WhiteBalance",
        "ExposureMode",
        "DigitalZoomRatio",
        "FocalLengthIn35mmFormat",
        "SceneCaptureType",
        "SensingMethod",
        "DeviceSettingDescription",
    ],

    "exifEX": [
        "SerialNumber",
        "OwnerName",
        "CameraFirmware",
        "CameraElevationAngle",
        "Acceleration",
    ],

    "aux": [
        "Firmware",
        "ImageNumber",
        "Lens",
        "LensID",
        "LensInfo",
        "LensSerialNumber",
        "OwnerName",
        "SerialNumber",
    ],

    "xmp": [
        "CreatorTool",
    ],

    "dc": [
        "creator",
        "rights",
    ],

    "photoshop": [
        "Credit",
        "Source",
        "CaptionWriter",
    ],

    "xmpMM": [
        "DocumentID",
        "InstanceID",
        "OriginalDocumentID",
    ],
    },
    "IPTC": {
        65: "originating program",
        70: "program version",
        80: "by-line",
        85: "by-line title",
        110: "credit line",
        115: "source",
        116: "copyright notice",
        118: "contact",
        122: "writer/editor",
        184: "job id",
        185: "master document id",
        186: "short document id",
        187: "unique document id",
        188: "owner id",
        232: "exif camera info",
    }
}


def clean_exif(image_path, output_path, tags):
    exif_dict = piexif.load(image_path)

    for ifd_name, ifd_tags in tags.items():
        if ifd_name not in exif_dict:
            continue

        for tag_id in ifd_tags:
            exif_dict[ifd_name].pop(tag_id, None)

    exif_bytes = piexif.dump(exif_dict)

    temp_path = output_path + ".tmp.jpg"

    piexif.insert(exif_bytes, image_path, temp_path)
    os.replace(temp_path, output_path)

def clean_xmp(image_path, output_path, tags):
    # Copy the original if using a separate output file.
    if os.path.abspath(image_path) != os.path.abspath(output_path):
        shutil.copy2(image_path, output_path)

    with pyexiv2.Image(output_path) as image:
        xmp = image.read_xmp()

        changes = {}

        for namespace, properties in tags.items():
            for property_name in properties:
                tag_name = f"Xmp.{namespace}.{property_name}"

                # Only attempt to delete properties that exist.
                if tag_name in xmp:
                    changes[tag_name] = None

        if changes:
            image.modify_xmp(changes)

def clean_iptc(image_path, output_path, tags):
    info = IPTCInfo(image_path, force=True)

    for tag_id in tags:
        value = info[tag_id]

        if isinstance(value, (list, tuple)):
            info[tag_id] = []
        else:
            info[tag_id] = None

    temp_path = output_path + ".tmp.jpg"

    info.save_as(temp_path, options=["overwrite"])
    os.replace(temp_path, output_path)

def _clean_category(image_path, output_path, category_tags):
    shutil.copy2(image_path, output_path)

    # Remove XMP first.
    if "XMP" in category_tags:
        clean_xmp(
            output_path,
            output_path,
            category_tags["XMP"]
        )

    # Remove IPTC second.
    if "IPTC" in category_tags:
        clean_iptc(
            output_path,
            output_path,
            category_tags["IPTC"]
        )

    # Remove EXIF last.
    if "EXIF" in category_tags:
        clean_exif(
            output_path,
            output_path,
            category_tags["EXIF"]
        )

    return output_path

def clean_gps(image_path, output_path):
    return _clean_category(image_path, output_path, gps_tags)


def clean_date(image_path, output_path):
    return _clean_category(image_path, output_path, date_tags)


def clean_camera(image_path, output_path):
    return _clean_category(image_path, output_path, camera_tags)


def clean_all(image_path, output_path):
    all_tags = {
        "EXIF": {},
        "XMP": {},
        "IPTC": {}
    }

    for category in (gps_tags, date_tags, camera_tags):
        for format_name, tags in category.items():
            if format_name == "EXIF":
                for ifd_name, ifd_tags in tags.items():
                    all_tags["EXIF"].setdefault(ifd_name, {}).update(ifd_tags)

            elif format_name == "XMP":
                for namespace, properties in tags.items():
                    all_tags["XMP"].setdefault(namespace, []).extend(properties)

            elif format_name == "IPTC":
                all_tags["IPTC"].update(tags)

    return _clean_category(image_path, output_path, all_tags)