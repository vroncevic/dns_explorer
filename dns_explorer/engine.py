# -*- coding: UTF-8 -*-

'''
Module
    engine.py
Copyright
    Copyright (C) 2026 Vladimir Roncevic <elektron.ronca@gmail.com>
    dns_explorer is free software: you can redistribute it and/or modify it
    under the terms of the GNU General Public License as published by the
    Free Software Foundation, either version 3 of the License, or
    (at your option) any later version.
    dns_explorer is distributed in the hope that it will be useful, but
    WITHOUT ANY WARRANTY; without even the implied warranty of
    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.
    See the GNU General Public License for more details.
    You should have received a copy of the GNU General Public License along
    with this program. If not, see <http://www.gnu.org/licenses/>.
Info
    Main engine orchestrator class for Task Code Generator CLI.
'''

from __future__ import annotations

from collections.abc import Mapping
from logging import INFO, ERROR
from sys import stdout

from ats_utilities.base.engine import Base
from ats_utilities.logger.ilogger import ILogger
from ats_utilities.exceptions.ats_value_error import ATSValueError
from ats_utilities.exceptions.ats_type_error import ATSTypeError

from dns_explorer.setup.bundle import DNSExplorerBundle
from dns_explorer.setup.validator import DNSExplorerBundleValidator
from dns_explorer.infrastructure.cli.icli import ICLI

__author__ = 'Vladimir Roncevic'
__copyright__ = '(C) 2026, https://vroncevic.github.io/dns_explorer'
__credits__ = ['Vladimir Roncevic', 'Python Software Foundation']
__license__ = 'https://github.com/vroncevic/dns_explorer/blob/dev/LICENSE'
__version__ = '1.0.8'
__maintainer__ = 'Vladimir Roncevic'
__email__ = 'elektron.ronca@gmail.com'
__status__ = 'Updated'


class DNSExplorer(Base):
    '''
        Engine orchestrating the initialization and execution of DNSExplorer.

        It defines:

            :attributes:
                | _is_initialized - Flag indicating whether the engine is initialized.
                | _logger - The logger for logging messages.
                | _cli - The adapter for the command line interface.
            :methods:
                | __init__ - Initializes the engine with the bundle.
                | process - Runs the command adapter.
    '''

    _is_initialized: bool
    _logger: ILogger
    _cli: ICLI

    def __init__(self, bundle: DNSExplorerBundle) -> None:
        '''
            Initializes the DNSExplorer engine with adapters and services.

            :param bundle: DNSExplorer bundle containing adapters and services.
            :exceptions: None.
        '''
        self._is_initialized = False

        try:
            DNSExplorerBundleValidator.validate(bundle)

            # Initialize base engine
            super().__init__(bundle.base)

            # Mark as not initialized (waiting for other components to be initialized)
            self._is_initialized = False

            # Setting up primary inbound adapter (CLI interface)
            self._cli = bundle.cli

            # Mark as initialized (all components initialized)
            self._is_initialized = all(
                component.is_initialized() for component in [
                    bundle.base.option_manager,
                    bundle.service,
                    bundle.dns_resolver,
                    self._cli
                ] if component
            )

            # Setting up logger for tool engine
            self._logger = self.get_bundle().context_bundle.logger
            self._logger.write_log(INFO, '✅ dns_explorer: engine initialized successfully!')

        except (ATSValueError, ATSTypeError) as exc:
            stdout.write(f'❌ dns_explorer: {exc}!\n')

        except Exception as exc:
            stdout.write(f'❌ dns_explorer unexpected exception: {exc}!\n')

    def process(self, verbose: bool = False) -> bool:
        '''
            Processes the dns_explorer commands.

            :param verbose: Enable verbose output.
            :return: True if successful, False otherwise.
            :exceptions: None.
        '''
        result: Mapping[str, object] = {}

        try:
            if self.is_initialized():
                self._logger.write_log(INFO, '🔥 Starting execution command...')
                result = self._cli.run()
                self._logger.write_log(INFO, '✅ Execution finished!')

                if result.get('returncode') != 0:
                    self._logger.write_log(ERROR, f'❌ dns_explorer: {result.get("stderr") or "failed!"}')
                    return False

                self._logger.write_log(INFO, '✅ dns_explorer: done!')
                self._logger.write_log(INFO, '✅ dns_explorer: exiting successfully!')
                return True

            stdout.write('❌ dns_explorer: engine not initialized!\n')
            return False

        except (ATSValueError, ATSTypeError) as exc:
            stdout.write(f'❌ dns_explorer: {exc}!\n')
            return False

        except Exception as exc:
            stdout.write(f'❌ dns_explorer unexpected exception: {exc}!\n')
            return False
