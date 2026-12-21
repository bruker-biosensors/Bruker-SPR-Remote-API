import urllib.request
import urllib.parse
import json

class BrukerSprRemoteAPI:

    __html_space__ = "%20"
    __space__ = " "

    def __init__(self, url) :
        self.__url = url

    def __replaceSpace__(self, value: str) -> str :
        return value.replace(self.__space__, self.__html_space__)

    def CallApi(self, call) :
        url = self.__url + str(call)
        req = urllib.request.Request(url)
        r = urllib.request.urlopen(req).read()
        return json.loads(r.decode('utf-8'))

    def GetNamesOfMethods(self) -> list[str] :
        """
        Returns an array of all method names that are loaded in the current runset library.

        :return: Names of all methods.
        """
        return self.CallApi("GetNamesOfMethods")

    def GetNamesOfMethodsOfAssayType(self, assayType: str) -> list[str] :
        """
        Returns an array containing the names of all methods of the provided assay type that are loaded in the current runset library.

        :param assayType: The assay type (the list of assay types can be obtained using GetAssayTypesOfAllMethods).
        :return: Names of all methods of the provided assay type.
        """
        if not isinstance(assayType, str):
            raise TypeError(f"Parameter 'assayType' must be of type str, but got {type(assayType).__name__}")
        return self.CallApi(f"GetNamesOfMethodsOfAssayType?assayType={self.__replaceSpace__(assayType)}")

    def GetAssayTypesOfAllMethods(self) -> list[str] :
        """
        Returns an array containing the assay types of all methods that are loaded in the current runset library.

        :return: Distinct array of assay types.
        """
        return self.CallApi("GetAssayTypesOfAllMethods")

    def GetNameOfCurrentMethod(self) -> str :
        """
        Returns the name of the method that is currently running or selected for running. Returns an empty string if there is no method selected.

        :return: Method name, or an empty string if no method is selected.
        """
        return self.CallApi("GetNameOfCurrentMethod")

    def GetAssayTypeOfCurrentMethod(self) -> str :
        """
        Returns the assay type of the method that is currently running or selected for running. Returns an empty string if there is no method selected.

        :return: Assay type, or an empty string if no method is selected.
        """
        return self.CallApi("GetAssayTypeOfCurrentMethod")

    def GetAssayTypeOfMethod(self, methodName: str) -> str :
        """
        Returns the assay type of the method with the given name. Returns an empty string if there is no method with the given name in the runset library.

        :param methodName: Name of a method.
        :return: Assay type of the method, or an empty string if not found in the runset library.
        """
        if not isinstance(methodName, str):
            raise TypeError(f"Parameter 'methodName' must be of type str, but got {type(methodName).__name__}")
        return self.CallApi(f"GetAssayTypeOfMethod?methodName={self.__replaceSpace__(methodName)}")

    def GetNamesOfRunsets(self) -> list[str] :
        """
        Returns an array of all runset names that are loaded in the current runset library.

        :return: Names of all runsets.
        """
        return self.CallApi("GetNamesOfRunsets")

    def GetNamesOfRunsetsOfAssayType(self, assayType: str) -> list[str] :
        """
        Returns an array containing the names of all runsets of the provided assay type that are loaded in the current runset library.

        :param assayType: The assay type (the list of assay types can be obtained using GetAssayTypesOfAllRunsets).
        :return: Names of all runsets of the provided assay type.
        """
        if not isinstance(assayType, str):
            raise TypeError(f"Parameter 'assayType' must be of type str, but got {type(assayType).__name__}")
        return self.CallApi(f"GetNamesOfRunsetsOfAssayType?assayType={self.__replaceSpace__(assayType)}")

    def GetAssayTypesOfAllRunsets(self) -> list[str] :
        """
        Returns an array containing the assay types of all runsets that are loaded in the current runset library.

        :return: Distinct array of assay types.
        """
        return self.CallApi("GetAssayTypesOfAllRunsets")

    def GetNameOfCurrentRunset(self) -> str :
        """
        Returns the name of the runset that is currently running or selected for running. Returns an empty string if there is no runset selected.

        :return: Runset name, or an empty string if no runset is selected.
        """
        return self.CallApi("GetNameOfCurrentRunset")

    def GetAssayTypeOfCurrentRunset(self) -> str :
        """
        Returns the assay type of the runset that is currently running or selected for running. Returns an empty string if there is no runset selected.

        :return: Assay type, or an empty string if no runset is selected.
        """
        return self.CallApi("GetAssayTypeOfCurrentRunset")

    def GetAssayTypeOfRunset(self, runsetName: str) -> str :
        """
        Returns the assay type of the runset with the given name. Returns an empty string if there is no runset with the given name in the runset library.

        :param runsetName: Name of a runset.
        :return: Assay type of the runset, or an empty string if not found in the runset library.
        """
        if not isinstance(runsetName, str):
            raise TypeError(f"Parameter 'runsetName' must be of type str, but got {type(runsetName).__name__}")
        return self.CallApi(f"GetAssayTypeOfRunset?runsetName={self.__replaceSpace__(runsetName)}")

    def GetMethodNamesOfRunset(self, runsetName: str) -> list[str] :
        """
        Returns the names of the methods in the runset with the given name.

        :param runsetName: Name of a runset.
        :return: Ordered array of method names in the runset.
        """
        if not isinstance(runsetName, str):
            raise TypeError(f"Parameter 'runsetName' must be of type str, but got {type(runsetName).__name__}")
        return self.CallApi(f"GetMethodNamesOfRunset?runsetName={self.__replaceSpace__(runsetName)}")

    def SelectMethod(self, methodName: str) -> bool :
        """
        Selects the specified method for running. Returns 'false' if the method could not be selected. Check for error messages in that case. Possible reasons are that the operation mode doesn't allow to select a method or that the method with the provided name doesn't exist in the runset library.

        :param methodName: Name of a method.
        :return: true if the method was successfully selected; otherwise, false.
        """
        if not isinstance(methodName, str):
            raise TypeError(f"Parameter 'methodName' must be of type str, but got {type(methodName).__name__}")
        return self.CallApi(f"SelectMethod?methodName={self.__replaceSpace__(methodName)}")

    def SelectRunset(self, runsetName: str) -> bool :
        """
        Selects the specified runset for running. Returns 'false' if the runset could not be selected. Check for error messages in that case. Possible reasons are that the operation mode doesn't allow to select a runset or that the runset with the provided name doesn't exist in the runset library.

        :param runsetName: Name of a runset.
        :return: true if the runset was successfully selected; otherwise, false.
        """
        if not isinstance(runsetName, str):
            raise TypeError(f"Parameter 'runsetName' must be of type str, but got {type(runsetName).__name__}")
        return self.CallApi(f"SelectRunset?runsetName={self.__replaceSpace__(runsetName)}")

    def CreateRunset(self, methodNames: list[str]) -> bool :
        """
        Creates a runset that contains the methods specified by the passed array of method names and selects the runset for running. Returns 'false' if the runset couldn't be created. Check for error messages in that case. Possible reasons are that the operation mode doesn't allow to select a runset or that one or more methods with the provided names do not exist in the runset library.

        :param methodNames: Ordered array of method names.
        :return: true if the runset was successfully created; otherwise, false.
        """
        if not isinstance(methodNames, list) or not all(isinstance(x, str) for x in methodNames):
            raise TypeError(f"Parameter 'methodNames' must be of type list[str], but got {type(methodNames).__name__}")
        query_parts = []
        query_parts.extend([f"methodNames={self.__replaceSpace__(str(item))}" for item in methodNames])
        return self.CallApi(f"CreateRunset?" + "&".join(query_parts))

    def SetSamplePlateId(self, methodIndex: int, plateId: str) -> bool :
        """
        Assigns an ID to the exchangeable plate of the method with the specified index in the currently selected runset. Returns 'false' if the index of the method is out of range or if the method with the given index doesn't use a sample plate. Check for errors in this case. This is only implemented for MASS-1 platform and will throw a NotSupportedException on SPR #64.

        :param methodIndex: Index of the method in the runset for which the plate ID is assigned.
        :param plateId: ID of the plate.
        :return: true if the plate ID was successfully assigned; otherwise, false.
        :raises NotSupportedException: Thrown if not MASS-1 platform.
        """
        if not isinstance(methodIndex, int) or isinstance(methodIndex, bool):
            raise TypeError(f"Parameter 'methodIndex' must be of type int, but got {type(methodIndex).__name__}")
        if not isinstance(plateId, str):
            raise TypeError(f"Parameter 'plateId' must be of type str, but got {type(plateId).__name__}")
        return self.CallApi(f"SetSamplePlateId?methodIndex={methodIndex}&plateId={self.__replaceSpace__(plateId)}")

    def GetSamplePlateId(self, methodIndex: int) -> str :
        """
        Gets the ID of the sample plate of the method with the given index in the current runset. Returns an empty string if the index is out of range, if there is no runset, no plate, or the plate doesn't have an ID assigned. This is only implemented for MASS-1 platform and will throw a NotSupportedException on SPR #64.

        :param methodIndex: Index of the method in the current runset.
        :return: ID of the sample plate, or an empty string if not available.
        :raises NotSupportedException: Thrown if not MASS-1 platform.
        """
        if not isinstance(methodIndex, int) or isinstance(methodIndex, bool):
            raise TypeError(f"Parameter 'methodIndex' must be of type int, but got {type(methodIndex).__name__}")
        return self.CallApi(f"GetSamplePlateId?methodIndex={methodIndex}")

    def GetCurrentSamplePlateId(self) -> str :
        """
        Gets the ID of the sample plate that is currently inside the machine. Returns an empty string if there is no plate inside the machine or the ID is unknown. This is only implemented for MASS-1 platform and will throw a NotSupportedException on SPR #64.

        :return: ID of the sample plate inside the machine, or an empty string if no plate is inside or the ID is unknown.
        :raises NotSupportedException: Thrown if not MASS-1 platform.
        """
        return self.CallApi("GetCurrentSamplePlateId")

    def SetPlateId(self, methodIndex: int, plateId: str, deckLocation: str) -> bool :
        """
        Assigns an ID to the plate at the provided deck location of the method with the specified index in the currently selected runset. Returns 'false' if the method index is out of range or the method with the given index doesn't use a sample plate. Check for errors in this case.

        :param methodIndex: Index of the method in the runset for which the plate ID is assigned.
        :param plateId: ID of the plate.
        :param deckLocation: Name of the deck location where the plate is located.
        :return: true if the plate ID was successfully assigned; otherwise, false.
        :raises ArgumentException: Thrown if location does not exist on deck.
        """
        if not isinstance(methodIndex, int) or isinstance(methodIndex, bool):
            raise TypeError(f"Parameter 'methodIndex' must be of type int, but got {type(methodIndex).__name__}")
        if not isinstance(plateId, str):
            raise TypeError(f"Parameter 'plateId' must be of type str, but got {type(plateId).__name__}")
        if not isinstance(deckLocation, str):
            raise TypeError(f"Parameter 'deckLocation' must be of type str, but got {type(deckLocation).__name__}")
        return self.CallApi(f"SetPlateId?methodIndex={methodIndex}&plateId={self.__replaceSpace__(plateId)}&deckLocation={self.__replaceSpace__(deckLocation)}")

    def GetPlateId(self, methodIndex: int, deckLocation: str) -> str :
        """
        Gets the ID of the plate at the provided deck location of the method with the given index in the current runset. Returns an empty string if the index is out of range, if there is no runset, no plate, or the plate doesn't have an ID assigned.

        :param methodIndex: Index of the method in the current runset.
        :param deckLocation: Name of the deck location where the plate is located.
        :return: ID of the plate, or an empty string if not available.
        :raises ArgumentException: Thrown if location does not exist on deck.
        """
        if not isinstance(methodIndex, int) or isinstance(methodIndex, bool):
            raise TypeError(f"Parameter 'methodIndex' must be of type int, but got {type(methodIndex).__name__}")
        if not isinstance(deckLocation, str):
            raise TypeError(f"Parameter 'deckLocation' must be of type str, but got {type(deckLocation).__name__}")
        return self.CallApi(f"GetPlateId?methodIndex={methodIndex}&deckLocation={self.__replaceSpace__(deckLocation)}")

    def GetCurrentPlateId(self, deckLocation: str) -> str :
        """
        Gets the ID of the plate that is currently inside the machine at the provided deck location. Returns an empty string if there is no plate or ID is unknown. This is only implemented for MASS-1 platform and will throw a NotSupportedException on SPR #64.

        :param deckLocation: Name of the deck location where the plate is located.
        :return: ID of the plate, or an empty string if no plate is present or the ID is unknown.
        :raises ArgumentException: Thrown if location does not exist on deck.
        :raises NotSupportedException: Thrown if not MASS-1 platform.
        """
        if not isinstance(deckLocation, str):
            raise TypeError(f"Parameter 'deckLocation' must be of type str, but got {type(deckLocation).__name__}")
        return self.CallApi(f"GetCurrentPlateId?deckLocation={self.__replaceSpace__(deckLocation)}")

    def GetDeckLocations(self) -> list[str] :
        """
        Returns an array of all deck location names.

        :return: Names of all deck locations.
        """
        return self.CallApi("GetDeckLocations")

    def MoveSamplePlateTrayOut(self) -> bool :
        """
        Moves the sample plate tray out of the machine so that the plate mover can get or put a plate from it. Returns 'false' if this is not possible. This might be the case if there is a runset or maintenance procedure currently running or if a reset is required. Check for errors in this case. This is only implemented for MASS-1 platform and will throw a NotSupportedException on SPR #64.

        :return: true if the sample plate tray was moved out; otherwise, false.
        :raises NotSupportedException: Thrown if not MASS-1 platform.
        """
        return self.CallApi("MoveSamplePlateTrayOut")

    def MoveSamplePlateTrayIn(self) -> bool :
        """
        Moves the sample plate tray into the housing. Returns 'false' if this is not possible. This might be the case if there is a runset or a maintenance procedure is currently running or if a reset is required. Check for errors in this case. This is only implemented for MASS-1 platform and will throw a NotSupportedException on SPR #64.

        :return: true if the sample plate tray was moved in; otherwise, false.
        :raises NotSupportedException: Thrown if not MASS-1 platform.
        """
        return self.CallApi("MoveSamplePlateTrayIn")

    def MoveReagentPlateTrayOut(self) -> bool :
        """
        Moves the reagent plate tray out of the device so the plate mover can get or put a plate from it. Returns 'false' if this is not possible. This might be the case if there is a runset or maintenance procedure currently running or if a reset is required. Check for errors in this case. This is only implemented for MASS-1 platform and will throw a NotSupportedException on SPR #64.

        :return: true if the reagent plate tray was moved out; otherwise, false.
        :raises NotSupportedException: Thrown if not MASS-1 platform.
        """
        return self.CallApi("MoveReagentPlateTrayOut")

    def MoveReagentPlateTrayIn(self) -> bool :
        """
        Moves the reagent plate tray into the housing. Returns 'false' if this is not possible. This might be the case if there is a runset or maintenance procedure is currently running or if a reset is required. Check for errors in this case. This is only implemented for MASS-1 platform and will throw a NotSupportedException on SPR #64.

        :return: true if the reagent plate tray was moved in; otherwise, false.
        :raises NotSupportedException: Thrown if not MASS-1 platform.
        """
        return self.CallApi("MoveReagentPlateTrayIn")

    def OpenSideDoor(self) -> bool :
        """
        Opens the side door so that a plate mover can exchange a plate on the plate deck. This is only implemented for SPR #64 and will throw a NotSupportedException on MASS-1 platform.

        :return: true if the side door was opened; otherwise, false.
        :raises NotSupportedException: Thrown if not SPR #64.
        """
        return self.CallApi("OpenSideDoor")

    def CloseSideDoor(self) -> bool :
        """
        Closes the side door after a plate mover has exchanged a plate on the plate deck. This is only implemented for SPR #64 and will throw a NotSupportedException on MASS-1 platform.

        :return: true if the side door was closed; otherwise, false.
        :raises NotSupportedException: Thrown if not SPR #64.
        """
        return self.CallApi("CloseSideDoor")

    def StartSelectedRunset(self) -> bool :
        """
        Starts the currently selected runset. Returns 'false' if this is not possible. Check for errors in this case. Possible reasons might be that the system is not ready, is on error, or there is no selected runset.

        :return: true if the runset was started; otherwise, false.
        """
        return self.CallApi("StartSelectedRunset")

    def StartSelectedRunsetFrom(self, methodIndex: int) -> bool :
        """
        Starts the selected runset starting from the method with the given index. Returns 'false' if this is not possible. Check for errors in this case. Possible reasons might be that the system is not ready, is on error, the index of the method is out of range, or no runset is selected.

        :param methodIndex: Index of the method in the runset from which the runset is started.
        :return: true if the runset was started; otherwise, false.
        """
        if not isinstance(methodIndex, int) or isinstance(methodIndex, bool):
            raise TypeError(f"Parameter 'methodIndex' must be of type int, but got {type(methodIndex).__name__}")
        return self.CallApi(f"StartSelectedRunsetFrom?methodIndex={methodIndex}")

    def PauseRunsetAfter(self, pauseMode: int) -> bool :
        """
        Pauses the runset that is currently running. The pauseMode argument sets when the runset is paused (1 = after current command, 2 = after current cycle, 3 = after current method). Returns 'false' if this is not possible because there is currently no runset running.

        :param pauseMode: 1 = pause after current command, 2 = pause after current cycle, 3 = pause after current method.
        :return: true if the runset was paused; otherwise, false.
        """
        if not isinstance(pauseMode, int) or isinstance(pauseMode, bool):
            raise TypeError(f"Parameter 'pauseMode' must be of type int, but got {type(pauseMode).__name__}")
        return self.CallApi(f"PauseRunsetAfter?pauseMode={pauseMode}")

    def ResumeRunset(self) -> bool :
        """
        Resumes the paused runset where it was paused. Returns 'false' if this is not possible. Check for errors in this case. Reasons might be that the operation mode is different from 'paused' or the device is not ready or on error.

        :return: true if the runset was resumed; otherwise, false.
        """
        return self.CallApi("ResumeRunset")

    def ResetRunset(self) -> bool :
        """
        Resets the status of the runset after it was interrupted. Returns 'false' if this is not possible because the runset is currently running or if there is no runset to reset. Running the reset method multiple times on the same runset is possible.

        :return: true if the runset was reset; otherwise, false.
        """
        return self.CallApi("ResetRunset")

    def AbortScript(self) -> bool :
        """
        Aborts the currently running script immediately. That can either be a runset or a maintenance command. Returns 'false' if this is not possible because there is nothing running or the running script is already a cancel script (since the device runs a script to clean up the flow cell when interrupted in the middle of an injection).

        :return: true if the script was aborted; otherwise, false.
        """
        return self.CallApi("AbortScript")

    def LeaveStandby(self) -> bool :
        """
        Leaves the standby mode. Returns 'false' if the machine is not in standby mode when this API method is called.

        :return: true if the machine left standby mode; otherwise, false.
        """
        return self.CallApi("LeaveStandby")

    def SetStandbyAfterFinish(self, goToStandby: bool) -> bool :
        """
        Sets whether the device should go into standby mode after the runset has finished. Always return true.

        :param goToStandby: Option whether the device should go into standby mode after the runset has finished.
        :return: Always true.
        """
        if not isinstance(goToStandby, bool):
            raise TypeError(f"Parameter 'goToStandby' must be of type bool, but got {type(goToStandby).__name__}")
        return self.CallApi(f"SetStandbyAfterFinish?goToStandby={str(goToStandby).lower()}")

    def GetStandbyAfterFinish(self) -> bool :
        """
        Gets whether the device should go into standby mode after the runset has finished.

        :return: true if the device goes into standby mode after finishing the runset; otherwise, false.
        """
        return self.CallApi("GetStandbyAfterFinish")

    def GetNamesOfMaintenanceProcedures(self) -> list[str] :
        """
        Returns an array containing the names of all maintenance commands that are available and can be run without user interaction.

        :return: Names of all available maintenance procedures.
        """
        return self.CallApi("GetNamesOfMaintenanceProcedures")

    def RunMaintenanceProcedure(self, procedureName: str) -> bool :
        """
        Starts the maintenance procedure with the given name. Returns 'false' if this is not possible. Check for errors in this case. Reasons might be that the device is not ready or there is already something running.

        :param procedureName: Name of the maintenance procedure to be run.
        :return: true if the maintenance procedure was started; otherwise, false.
        """
        if not isinstance(procedureName, str):
            raise TypeError(f"Parameter 'procedureName' must be of type str, but got {type(procedureName).__name__}")
        return self.CallApi(f"RunMaintenanceProcedure?procedureName={self.__replaceSpace__(procedureName)}")

    def GetOperationMode(self) -> int :
        """
        Gets the current operation mode of the device. The meaning of the return value can be found in the section OperationMode.

        :return: Integer value representing the operation mode. See OperationMode for further details.
        """
        return self.CallApi("GetOperationMode")

    def IsChipDocked(self) -> int :
        """
        Gets whether a chip is docked. The meaning of the return value can be found in the section DockState.

        :return: Integer value representing the dock state. See DockState for further details.
        """
        return self.CallApi("IsChipDocked")

    def IsSamplePlateTrayIn(self) -> int :
        """
        Checks whether the sample plate tray is inside the machine. Returns '1' = inside, '0' = outside, '-1' = unknown. This is only implemented for MASS-1 platform and will throw a NotSupportedException on SPR #64.

        :return: 1 = inside, 0 = outside, -1 = unknown.
        :raises NotSupportedException: Thrown if not MASS-1 platform.
        """
        return self.CallApi("IsSamplePlateTrayIn")

    def IsReagentPlateTrayIn(self) -> int :
        """
        Checks whether the reagent plate tray is inside the machine. Returns '1' = inside, '0' = outside, '-1' = unknown. This is only implemented for MASS-1 platform and will throw a NotSupportedException on SPR #64.

        :return: 1 = inside, 0 = outside, -1 = unknown.
        :raises NotSupportedException: Thrown if not MASS-1 platform.
        """
        return self.CallApi("IsReagentPlateTrayIn")

    def IsSideDoorOpen(self) -> int :
        """
        Checks whether the side door is open. Returns '1' = open, '0' = closed, '-1' = unknown. This is only implemented for SPR #64 and will throw a NotSupportedException on MASS-1 platform.

        :return: 1 = open, 0 = closed, -1 = unknown.
        :raises NotSupportedException: Thrown if not SPR #64.
        """
        return self.CallApi("IsSideDoorOpen")

    def HasMessage(self) -> bool :
        """
        Checks whether the server's message loop contains at least one new message.

        :return: true if there is at least one message in the queue; otherwise, false.
        """
        return self.CallApi("HasMessage")

    def GetMessage(self) -> list[str] :
        """
        Gets the first message from the server's message queue. A message consists of three strings in an array where the first string is a time stamp formatted like yyyyMMdd-hhmmss.fff, the second gives information about the type of message (Error, Warning, DataSaved, OperationModeChanged, …), and the third string is the message itself. Call this method on a regular base using polling and check the result for null or use the HasMessage method first. A complete list of error types can be found in Error Types.

        :return: Array of three strings representing the message (timestamp, type, message), or null if no message is available.
        """
        return self.CallApi("GetMessage")

    def HasErrors(self) -> bool :
        """
        Checks whether there are any errors that are not covered by the operation mode.

        :return: true if there are errors not covered by the operation mode; otherwise, false.
        """
        return self.CallApi("HasErrors")

    def GetErrors(self) -> list[str] :
        """
        Gets an array of strings with information about errors like 'no data', 'runset error', ...

        :return: Array of current errors.
        """
        return self.CallApi("GetErrors")

    def HasWarnings(self) -> bool :
        """
        Checks whether there are any warnings that are not covered by the operation mode.

        :return: true if there are warnings not covered by the operation mode; otherwise, false.
        """
        return self.CallApi("HasWarnings")

    def GetWarnings(self) -> list[str] :
        """
        Gets an array of strings with information about warnings like 'temperature unstable', 'runset warning', ...

        :return: Array of current warnings.
        """
        return self.CallApi("GetWarnings")
