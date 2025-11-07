// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

// Interface for ERC20 (USDT)
interface IERC20 {
    function transfer(address recipient, uint256 amount) external returns (bool);
    function balanceOf(address account) external view returns (uint256);
    function allowance(address owner, address spender) external view returns (uint256);
    function approve(address spender, uint256 amount) external returns (bool);
    function transferFrom(address sender, address recipient, uint256 amount) external returns (bool);
}

contract StablecoinTransfer {
    // USDT contract address on Sepolia
    address public usdtAddress = 0x7169D38820dfd117C3FA1f22a697dBA58d90BA06; // Sepolia USDT address

    // ETH Transfer Event
    event ETHTransfer(address indexed from, address indexed to, uint256 amount);

    // USDT Transfer Event
    event USDTTransfer(address indexed from, address indexed to, uint256 amount);

    // Transfer ETH
    function sendETH(address payable _to) public payable {
        require(msg.value > 0, "Amount must be greater than 0");
        (bool sent, ) = _to.call{value: msg.value}("");
        require(sent, "Failed to send ETH");
        emit ETHTransfer(msg.sender, _to, msg.value);
    }

    // Transfer USDT
    function sendUSDT(address _to, uint256 _amount) public {
        IERC20 usdt = IERC20(usdtAddress);
        require(usdt.transferFrom(msg.sender, _to, _amount), "USDT transfer failed");
        emit USDTTransfer(msg.sender, _to, _amount);
    }
}