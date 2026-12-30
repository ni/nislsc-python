"""Initialize and manage the SLSC library interface.

This module provides the Library class for managing the SLSC library 
interface that handles driver initialization, error management, and
language configuration for SLSC hardware operations. 
"""

from __future__ import annotations
from types import TracebackType

from typing_extensions import Self

from nislsc.constants import Language
from nislsc.utils import _select_interpreter, get_library_version  # pyright: ignore[reportPrivateUsage]


class Library:
    """Initialize SLSC driver software interface.
    
    Create a library handle to access SLSC driver functionality and manage
    driver resources. This class provides the foundation for creating
    sessions that connect to actual hardware devices.
    """

    def __init__(self, language: Language = Language.CURRENT_THREAD_LOCALE) -> None:
        """Create a Library instance.

        Args:
            language: The language to use for error messages and outputs.
        """
        self._interpreter = _select_interpreter()
        self._interpreter._library_handle = self.initialize_library(get_library_version())  # pyright: ignore[reportPrivateUsage]
        self._interpreter._language = language  # pyright: ignore[reportPrivateUsage]

    def __enter__(self) -> Self:
        """Enter the runtime context related to this object.

        Returns:
           The library object itself.
        """
        return self
  
    def __exit__(self, type: type[BaseException] | None, value: BaseException | None, traceback: TracebackType | None) -> None:
        """Exit the runtime context and finalize the Library instance.

        Args:
            type: The exception type, if an exception was raised, otherwise 
                None.
            value: The exception value, if an exception was raised, otherwise
                None.
            traceback: The traceback, if an exception was raised, otherwise 
                None.
        """
        self.close()

    @property
    def language(self) -> Language:
        """Get the current language setting.

        Returns:
            An enum representing the current language.
        """
        return self._interpreter._language  # pyright: ignore[reportPrivateUsage]

    @language.setter
    def language(self, language: Language) -> None:
        """Set the language for error messages and other outputs.

        Args:
            language: The language to set.
        """
        self._interpreter._language = language  # pyright: ignore[reportPrivateUsage]

    def close(self) -> None:
        """Close the Library instance."""
        if self._interpreter._library_handle != 0:  # pyright: ignore[reportPrivateUsage]
            self._interpreter.finalize_library(self._interpreter._library_handle)  # pyright: ignore[reportPrivateUsage]
            self._interpreter._library_handle = 0  # pyright: ignore[reportPrivateUsage]

    def initialize_library(self, version: int) -> int:
        """Return a library handle to identify the SLSC library.
        
        You must call this function at least once for the application.
        
        The 'version' parameter must be set to the NISLSC_LIBRARY_VERSION
        constant. If you are building a DLL, do not call InitializeLibrary from
        DllMain or a C++ static initializer/destructor.
        
        Args:
            version: Version of the SLSC library used to compile this
                application. Pass NISLSC_LIBRARY_VERSION for this parameter.
        
        Returns:
            New instance of Library object.
        """
        library_handle = self._interpreter.initialize_library(version)
        return library_handle

    def get_error_description(self, status_code: int, language: Language = Language.UNDEFINED) -> str:
        """Return the error description for the specified status code.
        
        Args:
            status_code: Status code to look up.
            language: Language to return error information in.
        
        Returns:
            Error description text.
        """
        language = self._interpreter._language if language == Language.UNDEFINED else language  # pyright: ignore[reportPrivateUsage]
        error_description = self._interpreter.get_error_description(self._interpreter._library_handle, status_code, language)  # pyright: ignore[reportPrivateUsage]
        return error_description

