document.addEventListener('DOMContentLoaded', () => {
    const connectBtn = document.getElementById('connectWallet');
    const transactionForm = document.getElementById('transactionForm');
    const usdtForm = document.getElementById('usdtForm');
    const transactionsList = document.getElementById('transactions');

    // Connect MetaMask Wallet
    connectBtn.addEventListener('click', async () => {
        if (typeof window.ethereum !== 'undefined') {
            try {
                const accounts = await ethereum.request({ method: 'eth_requestAccounts' });
                connectBtn.innerHTML = `Connected: ${accounts[0].slice(0,6)}...`;

                // Show both ETH and USDT forms when wallet connects
                transactionForm.style.display = 'block';
                setTimeout(() => { usdtForm.style.display = 'block'; }, 500);

                loadTransactions();
            } catch (error) {
                console.error(error);
            }
        } else {
            alert('Please install MetaMask!');
        }
    });

    // Handle ETH Transaction Submission
    document.getElementById('sendTransaction').addEventListener('click', async () => {
        const receiver = document.getElementById('receiverAddress').value;
        const amount = document.getElementById('amount').value;
        
        const txParams = {
            from: ethereum.selectedAddress,
            to: receiver,
            value: Web3.utils.toHex(Web3.utils.toWei(amount, 'ether')),
            gas: Web3.utils.toHex(21000)
        };

        try {
            const txHash = await ethereum.request({
                method: 'eth_sendTransaction',
                params: [txParams]
            });

            // Store ETH transaction in database
            await fetch('/add_transaction', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({
                    type: 'ETH',
                    txHash: txHash,
                    from: ethereum.selectedAddress,
                    to: receiver,
                    value: amount
                })
            });

            loadTransactions();
        } catch (error) {
            console.error(error);
        }
    });

    // Handle USDT Transaction Submission
    document.getElementById('sendUSDT').addEventListener('click', async () => {
        const receiver = document.getElementById('usdtReceiverAddress').value;
        const amount = document.getElementById('usdtAmount').value;

        if (!window.ethereum || !window.web3) {
            alert("Please install MetaMask!");
            return;
        }

        const web3 = new Web3(window.ethereum);

        // ✅ Replace with the actual USDT contract address for your network
        const usdtContractAddress = "0x7169d38820dfd117c3fa1f22a697dba58d90ba06"; // Mainnet USDT

        // ✅ ERC-20 ABI (Only Transfer Function)
        const usdtABI = [
            {
                "constant": false,
                "inputs": [
                    { "name": "_to", "type": "address" },
                    { "name": "_value", "type": "uint256" }
                ],
                "name": "transfer",
                "outputs": [{ "name": "", "type": "bool" }],
                "type": "function"
            }
        ];

        try {
            const usdtContract = new web3.eth.Contract(usdtABI, usdtContractAddress);
            const accounts = await web3.eth.getAccounts();

            // Convert amount to smallest unit (USDT uses 6 decimal places)
            const usdtAmount = web3.utils.toBN(amount * 10 ** 6);

            // Send USDT using `transfer`
            const tx = await usdtContract.methods.transfer(receiver, usdtAmount.toString())
                .send({ from: accounts[0] });

            console.log("USDT Transaction Hash:", tx.transactionHash);

            // Store USDT transaction in database
            await fetch('/add_transaction', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    type: 'USDT',
                    txHash: tx.transactionHash,
                    from: accounts[0],
                    to: receiver,
                    value: amount
                })
            });

            loadTransactions();
        } catch (error) {
            console.error(error);
            alert("USDT transaction failed! Check the console for details.");
        }
    });

 // Open a new project (localhost) when Transfer Fiat Currency button is clicked
 document.getElementById('transferFiat').addEventListener('click', () => {
    // Redirect to the other project's page (change the port or URL as required)
    window.location.href = "http://127.0.0.1:5000";  // Change to the desired port for the second project
});

    // Load transactions from database
    async function loadTransactions() {
        const response = await fetch('/transactions');
        const transactions = await response.json();

        transactionsList.innerHTML = transactions.map(tx => `
            <div class="transaction">
                <p>Hash: ${tx.tx_hash}</p>
                <p>From: ${tx.sender}</p>
                <p>To: ${tx.receiver}</p>
                <p>Amount: ${tx.amount} ${tx.type}</p>
            </div>
        `).join('');
    }
});
