from web3 import Web3

import json
from solcx import compile_standard, install_solc, set_solc_version

# Force install and set solc version
install_solc('0.8.0')
set_solc_version('0.8.0')

# Connect to Ganache
w3 = Web3(Web3.HTTPProvider('http://127.0.0.1:7545'))
w3.eth.default_account = w3.eth.accounts[0]

# Compile contract
with open('contract.sol', 'r') as f:
    contract_source = f.read()

compiled_contract = compile_standard({
    "language": "Solidity",
    "sources": {"contract.sol": {"content": contract_source}},
    "settings": {
        "outputSelection": {
            "*": {"*": ["abi", "evm.bytecode"]}
        }
    }
})

# Rest of deployment code remains same...